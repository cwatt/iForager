"""state and ecoregion data screen for laetiporus and morchella.

reads the raw pulls (state facets, ecoregion counts, full us records per taxon)
plus the epa level iii shapefile (first arg), and writes summary tables and
charts to docs/data-screen/.

a "clean" presence = inaturalist research grade, 2015 or later, in the taxon's
season, coordinate uncertainty known and <= 1 km. inat's obscured records reach
gbif with ~20-30 km uncertainty, so the 1 km cut also drops them.
"""
import importlib.util
import sys
from pathlib import Path

import altair as alt
import geopandas as gpd
import polars as pl

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "docs" / "data-screen"
OUT.mkdir(parents=True, exist_ok=True)
INAT_KEY = "50c9509d-22c7-4a22-a47d-8c48425ef4a7"  # inaturalist research-grade dataset on gbif
seasons_dict = {"laetiporus": list(range(5, 12)), "morchella": list(range(3, 7))}
MIN_YEAR_N = 30  # a held-out year needs at least this many clean presences to score anything

spec = importlib.util.spec_from_file_location("pop", ROOT / "scripts" / "state-population.py")
pop_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pop_mod)
pop_df = pl.DataFrame({
    "state": list(pop_mod.POP_2020_M_DICT), "pop_m": list(pop_mod.POP_2020_M_DICT.values()),
}).with_columns(pl.col("state").replace_strict(pop_mod.REGION_DICT).alias("region"))

# ---- states and regions ----------------------------------------------------
# gbif's stateProvince has stray spellings; keep only exact state names (they hold >99% of records)
states_df = (
    pl.read_parquet(RAW / "state-facets.parquet")
    .join(pop_df, on="state", how="inner")
    .with_columns(
        (pl.col("n_target") / pl.col("pop_m")).alias("per_m_people"),
        (1000 * pl.col("n_target_season") / pl.col("n_fungi_season")).alias("per_1k_fungi"),
    )
    .sort("taxon", "n_target", descending=[False, True])
)
states_df.write_csv(OUT / "states.csv", float_precision=2)

region_df = (
    states_df.group_by("taxon", "region")
    .agg(pl.col("n_target", "n_target_season", "n_fungi_season", "pop_m").sum())
    .with_columns(
        (pl.col("n_target") / pl.col("pop_m")).alias("per_m_people"),
        (1000 * pl.col("n_target_season") / pl.col("n_fungi_season")).alias("per_1k_fungi"),
    )
    .sort("taxon", "n_target", descending=[False, True])
)
region_df.write_csv(OUT / "regions.csv", float_precision=2)

# ---- full records joined to full-resolution ecoregions ---------------------
eco_gdf = gpd.read_file(sys.argv[1])[["US_L3CODE", "US_L3NAME", "geometry"]]
eco_frames_ls, year_frames_ls, qc_rows_ls = [], [], []
for taxon_name, months_ls in seasons_dict.items():
    obs_df = pl.read_parquet(RAW / f"{taxon_name}-us.parquet")
    pts_gdf = gpd.GeoDataFrame(
        {"key": obs_df["key"].to_list()},
        geometry=gpd.points_from_xy(obs_df["decimalLongitude"].to_list(), obs_df["decimalLatitude"].to_list()),
        crs=4326,
    ).to_crs(eco_gdf.crs)
    joined_gdf = gpd.sjoin(pts_gdf, eco_gdf, how="left", predicate="within")
    key_eco_df = pl.DataFrame({
        "key": joined_gdf["key"].to_list(), "l3_code": joined_gdf["US_L3CODE"].to_list(),
    }, nan_to_null=True, strict=False).unique("key")
    obs_df = obs_df.join(key_eco_df, on="key", how="left").with_columns(
        (pl.col("datasetKey") == INAT_KEY).alias("is_inat_rg"),
        (pl.col("coordinateUncertaintyInMeters") <= 1000).fill_null(False).alias("is_precise"),
        (pl.col("year") >= 2015).fill_null(False).alias("is_recent"),
        pl.col("month").is_in(months_ls).fill_null(False).alias("is_season"),
    ).with_columns(
        (pl.col("is_inat_rg") & pl.col("is_precise") & pl.col("is_recent") & pl.col("is_season")).alias("is_clean")
    )
    obs_df.write_parquet(RAW / f"{taxon_name}-us-with-eco.parquet")
    qc_rows_ls.append(
        obs_df.select(
            pl.lit(taxon_name).alias("taxon"), pl.len().alias("n_all"),
            pl.col("is_inat_rg", "is_precise", "is_recent", "is_season", "is_clean").mean(),
            pl.col("l3_code").is_null().sum().alias("n_outside_l48"),
        )
    )
    clean_df = obs_df.filter(pl.col("is_clean") & pl.col("l3_code").is_not_null())
    qc_df = obs_df.filter(pl.col("l3_code").is_not_null()).group_by("l3_code").agg(
        pl.len().alias("n_all"),
        pl.col("is_clean").sum().alias("n_clean"),
        pl.col("is_precise").mean().alias("share_precise"),
    ).join(
        clean_df.group_by("l3_code").agg(
            pl.col("recordedBy").n_unique().alias("n_observers"),
            # top observer's share of clean records: high means one person drives the data
            (pl.col("recordedBy").value_counts(sort=True).first().struct.field("count") / pl.len()).alias("top_observer_share"),
            pl.col("species").is_null().mean().alias("share_genus_only"),
        ),
        on="l3_code", how="left",
    )
    year_df = clean_df.filter(pl.col("year") >= 2015).group_by("l3_code", "year").len("n")
    year_frames_ls.append(year_df.with_columns(pl.lit(taxon_name).alias("taxon")))
    years_ok_df = year_df.group_by("l3_code").agg(
        (pl.col("n") >= MIN_YEAR_N).sum().alias(f"years_ge_{MIN_YEAR_N}"),
        pl.col("n").filter(pl.col("year").is_between(2022, 2026)).min().alias("min_n_2022_2026"),
    )
    counts_df = pl.read_parquet(RAW / f"ecoregion-counts-{taxon_name}.parquet")
    eco_frames_ls.append(
        counts_df.join(qc_df, on="l3_code", how="left")
        .join(years_ok_df, on="l3_code", how="left")
        .with_columns(
            pl.lit(taxon_name).alias("taxon"),
            (1000 * pl.col("n_target_season") / pl.col("n_fungi_season")).alias("per_1k_fungi"),
            (pl.col("n_clean") / (pl.col("area_km2") / 1000)).alias("clean_per_1k_km2"),
        )
    )

qc_all_df = pl.concat(qc_rows_ls)
qc_all_df.write_csv(OUT / "record-quality.csv", float_precision=3)
eco_df = pl.concat(eco_frames_ls, how="diagonal").sort("taxon", "n_clean", descending=[False, True], nulls_last=True)
eco_df.write_csv(OUT / "ecoregions.csv", float_precision=3)
years_df = pl.concat(year_frames_ls)
years_df.write_csv(OUT / "ecoregion-years.csv")

# wide comparison: ecoregions that work for both taxa
both_df = (
    eco_df.select("taxon", "l3_code", "l3_name", "n_clean", "per_1k_fungi", f"years_ge_{MIN_YEAR_N}")
    .pivot(on="taxon", index=["l3_code", "l3_name"], values=["n_clean", "per_1k_fungi", f"years_ge_{MIN_YEAR_N}"])
    .sort("n_clean_morchella", descending=True, nulls_last=True)
)
both_df.write_csv(OUT / "ecoregions-both.csv", float_precision=2)

with pl.Config(tbl_rows=30, tbl_cols=20, tbl_width_chars=260, fmt_str_lengths=40):
    print(qc_all_df)
    print(region_df)
    print(states_df.filter(pl.col("taxon") == "morchella").head(15))
    for taxon_name in seasons_dict:
        print(eco_df.filter(pl.col("taxon") == taxon_name).select(
            "l3_code", "l3_name", "n_target_season", "n_fungi_season", "per_1k_fungi", "n_clean",
            "share_precise", "n_observers", "top_observer_share", "share_genus_only",
            f"years_ge_{MIN_YEAR_N}", "min_n_2022_2026").head(15))
    print(both_df.head(20))

# ---- charts ----------------------------------------------------------------
metric_names_dict = {
    "n_target": "raw records",
    "per_m_people": "records per million people",
    "per_1k_fungi": "per 1,000 in-season fungi records",
}
region_long_df = region_df.filter(pl.col("region") != "Alaska / Hawaii").unpivot(
    index=["taxon", "region"], on=list(metric_names_dict), variable_name="metric", value_name="value",
).with_columns(pl.col("metric").replace_strict(metric_names_dict))
region_chart = alt.Chart(region_long_df).mark_bar().encode(
    x=alt.X("value:Q", title=None),
    y=alt.Y("region:N", title=None, sort=["West Coast", "East Coast", "Midwest", "Inland South", "Arid / Mountain West"]),
    color=alt.Color("region:N", legend=None),
).properties(width=200, height=130).facet(
    column=alt.Column("metric:N", title=None, sort=list(metric_names_dict.values())),
    row=alt.Row("taxon:N", title=None),
).resolve_scale(x="independent").properties(
    title="Records by region: raw, per capita, and per unit of fungi-observing effort"
)
region_chart.save(OUT / "regions.png", scale_factor=2)

top_eco_df = eco_df.filter(pl.col("n_clean") >= 150).with_columns(
    pl.format("{} ({})", pl.col("l3_name"), pl.col("l3_code")).alias("ecoregion")
).with_columns(
    # label only the points that matter for the choice, so the chart stays readable
    pl.when(
        ((pl.col("taxon") == "morchella") & (pl.col("n_clean") >= 200))
        | ((pl.col("taxon") == "laetiporus") & ((pl.col("n_clean") >= 1000) | (pl.col("per_1k_fungi") >= 30)))
    ).then(pl.col("ecoregion")).otherwise(pl.lit("")).alias("label")
)
base = alt.Chart(top_eco_df).encode(
    x=alt.X("n_clean:Q", title="clean presences (iNat RG, 2015+, in season, ≤1 km)", scale=alt.Scale(type="log")),
    y=alt.Y("per_1k_fungi:Q", title="records per 1,000 in-season fungi records"),
)
eco_chart = (base.mark_circle(size=80) + base.mark_text(align="left", dx=6, fontSize=9).encode(text="label:N")).properties(
    width=480, height=320
).facet(row=alt.Row("taxon:N", title=None)).resolve_scale(y="independent", x="independent").properties(
    title="Ecoregions with ≥150 clean presences"
)
eco_chart.save(OUT / "ecoregions.png", scale_factor=2)
