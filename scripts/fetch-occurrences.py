"""pull every us occurrence of one taxon (with coordinates) from the gbif search api.

deep paging on gbif's search api gets very slow (a page at offset 30,000 took
over two minutes), so the pull is sliced by year, and by month inside big
years, which keeps every offset small.

usage: python scripts/fetch-occurrences.py <taxon_name> <gbif_taxon_key>
output: data/raw/<taxon_name>-us.parquet
"""
import sys
import time
from pathlib import Path

import polars as pl
import requests

GBIF_URL = "https://api.gbif.org/v1/occurrence/search"
TAXON_NAME, TAXON_KEY = sys.argv[1], int(sys.argv[2])  # e.g. laetiporus 2542160, morchella 2594601
OUT_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / f"{TAXON_NAME}-us.parquet"
base_params_dict = {
    "country": "US", "taxonKey": TAXON_KEY, "hasCoordinate": "true",
    "hasGeospatialIssue": "false",
}
fields_ls = [
    "key", "decimalLatitude", "decimalLongitude", "coordinateUncertaintyInMeters",
    "stateProvince", "year", "month", "eventDate", "species", "taxonRank",
    "datasetKey", "basisOfRecord", "informationWithheld", "recordedBy",
]


def get_json(params_dict: dict) -> dict:
    for attempt_int in range(5):
        try:
            resp = requests.get(GBIF_URL, params=params_dict, timeout=120)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as err:
            last_err = err
            time.sleep(2 ** attempt_int)
    raise last_err


def facet_counts(field_str: str, extra_dict: dict) -> dict:
    params_dict = {**base_params_dict, **extra_dict, "limit": 0, "facet": field_str, "facetLimit": 200}
    counts_ls = get_json(params_dict)["facets"][0]["counts"]
    return {c["name"]: c["count"] for c in counts_ls}


def fetch_slice(extra_dict: dict) -> list:
    rows_ls, offset_int = [], 0
    while True:
        page_dict = get_json({**base_params_dict, **extra_dict, "limit": 300, "offset": offset_int})
        for rec_dict in page_dict["results"]:
            row_dict = {f: rec_dict.get(f) for f in fields_ls}
            # keep issue flags as one string so the parquet schema stays flat
            row_dict["issues"] = ";".join(rec_dict.get("issues", []))
            rows_ls.append(row_dict)
        offset_int += 300
        if page_dict["endOfRecords"]:
            return rows_ls


if __name__ == "__main__":
    rows_ls = []
    year_counts_dict = facet_counts("year", {})
    for year_str, n_int in sorted(year_counts_dict.items()):
        if n_int <= 3000:
            rows_ls += fetch_slice({"year": year_str})
        else:
            for month_int in range(1, 13):
                rows_ls += fetch_slice({"year": year_str, "month": month_int})
        print(year_str, n_int, len(rows_ls), flush=True)
    # records with no year are not in any year slice
    total_int = get_json({**base_params_dict, "limit": 0})["count"]
    obs_df = pl.DataFrame(rows_ls, infer_schema_length=None).unique("key")
    print(f"pulled {obs_df.height} of {total_int} (the gap is records with no year)")
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    obs_df.write_parquet(OUT_PATH)
