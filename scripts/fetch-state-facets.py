"""state-level record counts from gbif facets, for the first-pass state screen.

for each target taxon: records per us state (all months), records in the
target's season, and target-group records (all fungi, kingdom key 5) in that
season. seasons come from the us month distribution of each taxon:
laetiporus may-nov (~95% of records), morchella mar-jun (~88%).
output: data/raw/state-facets.parquet (one row per taxon x state)
"""
from pathlib import Path

import polars as pl
import requests

GBIF_URL = "https://api.gbif.org/v1/occurrence/search"
OUT_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "state-facets.parquet"
targets_dict = {
    "laetiporus": (2542160, list(range(5, 12))),
    "morchella": (2594601, list(range(3, 7))),
}


def state_counts(taxon_key_int: int, months_ls: list | None) -> pl.DataFrame:
    params_ls = [
        ("country", "US"), ("taxonKey", taxon_key_int), ("hasCoordinate", "true"),
        ("hasGeospatialIssue", "false"), ("limit", 0), ("facet", "stateProvince"),
        ("facetLimit", 500),
    ]
    params_ls += [("month", m) for m in (months_ls or [])]
    resp = requests.get(GBIF_URL, params=params_ls, timeout=180)
    resp.raise_for_status()
    counts_ls = resp.json()["facets"][0]["counts"]
    return pl.DataFrame(counts_ls).rename({"name": "state", "count": "n"})


if __name__ == "__main__":
    frames_ls = []
    for taxon_name, (key_int, months_ls) in targets_dict.items():
        all_df = state_counts(key_int, None).rename({"n": "n_target"})
        season_df = state_counts(key_int, months_ls).rename({"n": "n_target_season"})
        fungi_df = state_counts(5, months_ls).rename({"n": "n_fungi_season"})
        frames_ls.append(
            fungi_df.join(all_df, on="state", how="left")
            .join(season_df, on="state", how="left")
            .fill_null(0)
            .with_columns(pl.lit(taxon_name).alias("taxon"))
        )
    states_df = pl.concat(frames_ls)
    states_df.write_parquet(OUT_PATH)
    print(states_df.sort("n_target", descending=True).head(20))
