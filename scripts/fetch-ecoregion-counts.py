"""count target-taxon and target-group (all fungi) records per epa level iii ecoregion.

gbif has no ecoregion filter, so each ecoregion is sent as a simplified wkt
polygon. the same simplified polygon is used for both counts, so the ratio
target / fungi is not biased by the simplification. both counts are limited to
the target's season. results are cached per ecoregion in a jsonl file so a
dropped run can resume.

usage: python scripts/fetch-ecoregion-counts.py <us_eco_l3.shp> <taxon_name> <taxon_key> <months, e.g. 5-11>
output: data/raw/ecoregion-counts-<taxon_name>.parquet
"""
import json
import sys
import time
from pathlib import Path

import geopandas as gpd
import polars as pl
import requests
import shapely
from shapely.geometry import MultiPolygon, Polygon
from shapely.geometry.polygon import orient

GBIF_URL = "https://api.gbif.org/v1/occurrence/search"
FUNGI_KEY = 5
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
MAX_WKT_CHARS = 2800  # gbif returns 400 once the url passes roughly 4k characters
MAX_PARTS = 12  # coastal ecoregions have hundreds of islands; keep the biggest pieces


def to_wkt(geom, tol_m: float) -> str:
    # simplify in albers metres, keep the largest pieces, then go to wgs84
    geom = geom.simplify(tol_m)
    parts_ls = list(geom.geoms) if isinstance(geom, MultiPolygon) else [geom]
    parts_ls = sorted(parts_ls, key=lambda p: p.area, reverse=True)
    parts_ls = [p for p in parts_ls[:MAX_PARTS] if p.area > 2e7] or parts_ls[:1]
    # drop interior holes: mostly small lakes, fine for a screen
    parts_ls = [Polygon(p.exterior) for p in parts_ls]
    geo = gpd.GeoSeries([MultiPolygon(parts_ls)], crs="ESRI:102039").to_crs(4326).iloc[0]
    # snap to a 0.001 degree grid (~100 m). set_precision keeps the result valid
    geo = shapely.set_precision(geo, 0.001)
    geo_parts_ls = list(geo.geoms) if isinstance(geo, MultiPolygon) else [geo]
    # gbif wants counter-clockwise exterior rings
    oriented_ls = [orient(p, sign=1.0) for p in geo_parts_ls]
    out_geom = MultiPolygon(oriented_ls) if len(oriented_ls) > 1 else oriented_ls[0]
    return shapely.to_wkt(out_geom, rounding_precision=3, trim=True)


def gbif_count(wkt_str: str, taxon_key_int: int, months_ls: list) -> int:
    params_ls = [
        ("geometry", wkt_str), ("taxonKey", taxon_key_int), ("hasCoordinate", "true"),
        ("hasGeospatialIssue", "false"), ("limit", 0),
    ] + [("month", m) for m in months_ls]
    for attempt_int in range(5):
        try:
            resp = requests.get(GBIF_URL, params=params_ls, timeout=180)
            resp.raise_for_status()
            return resp.json()["count"]
        except requests.RequestException as err:
            last_err = err
            time.sleep(2 ** attempt_int)
    raise last_err


if __name__ == "__main__":
    shp_path, taxon_name, taxon_key_int, months_str = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    first_int, last_int = (int(x) for x in months_str.split("-"))
    months_ls = list(range(first_int, last_int + 1))
    cache_path = RAW / f"ecoregion-counts-{taxon_name}.jsonl"
    done_dict = {}
    if cache_path.exists():
        for line_str in cache_path.read_text().splitlines():
            row_dict = json.loads(line_str)
            done_dict[row_dict["l3_code"]] = row_dict
    eco_gdf = gpd.read_file(shp_path).dissolve(by=["US_L3CODE", "US_L3NAME"]).reset_index()
    for rec in eco_gdf.itertuples():
        if rec.US_L3CODE in done_dict:
            continue
        tol_m = 2000.0
        wkt_str = to_wkt(rec.geometry, tol_m)
        while len(wkt_str) > MAX_WKT_CHARS:
            tol_m *= 1.5
            wkt_str = to_wkt(rec.geometry, tol_m)
        row_dict = {
            "l3_code": rec.US_L3CODE, "l3_name": rec.US_L3NAME,
            "area_km2": rec.geometry.area / 1e6, "simplify_tol_m": tol_m,
            "n_target_season": gbif_count(wkt_str, taxon_key_int, months_ls),
            "n_fungi_season": gbif_count(wkt_str, FUNGI_KEY, months_ls),
        }
        print(row_dict, flush=True)
        with cache_path.open("a") as fh:
            fh.write(json.dumps(row_dict) + "\n")
        done_dict[rec.US_L3CODE] = row_dict
    pl.DataFrame(list(done_dict.values())).write_parquet(RAW / f"ecoregion-counts-{taxon_name}.parquet")
