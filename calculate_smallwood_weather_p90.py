#!/usr/bin/env python3
"""Calculate field-by-field P90 values for BCWS Smallwood station 404."""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np


BASE_URL = (
    "https://www.for.gov.bc.ca/ftp/HPR/external/%21publish/"
    "BCWS_DATA_MART/{year}/{year}_BCWS_WX_OBS.csv"
)
IDENTIFIER_FIELDS = {"STATION_CODE", "STATION_NAME", "DATE_TIME"}
CATEGORICAL_FIELDS = {
    "DANGER_RATING",
    "SNOW_DEPTH_QUALITY",
    "PRECIP_PLUVIO1_STATUS",
    "PRECIP_PLUVIO2_STATUS",
    "PRECIP_RIT_STATUS",
}
CIRCULAR_FIELDS = {"HOURLY_WIND_DIRECTION"}


def read_url(url: str, station_code: str) -> tuple[list[str], list[dict[str, str]]] | None:
    process = subprocess.Popen(
        ["curl", "-fsSL", url],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    assert process.stdout is not None
    with process.stdout:
        text = io.TextIOWrapper(process.stdout, encoding="utf-8-sig", newline="")
        reader = csv.DictReader(text)
        fields = reader.fieldnames or []
        rows = [row for row in reader if row.get("STATION_CODE") == station_code]
    if process.wait() != 0:
        return None
    return fields, rows


def download_year(year: int, station_code: str) -> tuple[int, list[str], list[dict[str, str]]]:
    annual = read_url(BASE_URL.format(year=year), station_code)
    if annual is not None:
        fields, rows = annual
        return year, fields, rows

    # The archive switches from consolidated annual files to daily CSVs for
    # recent years before publishing a year-end consolidation.
    fields: list[str] = []
    rows: list[dict[str, str]] = []
    date = dt.date(year, 1, 1)
    while date.year == year:
        url = (
            "https://www.for.gov.bc.ca/ftp/HPR/external/%21publish/"
            f"BCWS_DATA_MART/{year}/{date.isoformat()}.csv"
        )
        daily = read_url(url, station_code)
        if daily is not None:
            daily_fields, daily_rows = daily
            if not fields:
                fields = daily_fields
            rows.extend(daily_rows)
        date += dt.timedelta(days=1)
    if not fields:
        raise RuntimeError(f"No annual or daily observation files found for {year}")
    return year, fields, rows


def numeric_values(rows: list[dict[str, str]], field: str) -> np.ndarray:
    values: list[float] = []
    for row in rows:
        value = (row.get(field) or "").strip()
        if not value:
            continue
        try:
            number = float(value)
        except ValueError:
            continue
        if np.isfinite(number):
            values.append(number)
    return np.asarray(values, dtype="float64")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--start-year", type=int, default=2016)
    parser.add_argument("--end-year", type=int, default=2025)
    parser.add_argument("--station-code", default="404")
    parser.add_argument("--station-name", default="SMALLWOOD")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("weather-analysis/smallwood-2016-2025"),
    )
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    years = list(range(args.start_year, args.end_year + 1))
    by_year: dict[int, list[dict[str, str]]] = {}
    fields: list[str] = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {
            executor.submit(download_year, year, args.station_code): year
            for year in years
        }
        for future in as_completed(futures):
            year, year_fields, rows = future.result()
            by_year[year] = rows
            if not fields:
                fields = year_fields
            print(f"downloaded {year}: {len(rows):,} Smallwood observations", flush=True)

    rows = [row for year in years for row in by_year[year]]
    if not rows:
        raise RuntimeError("No Smallwood station observations were found")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    raw_path = args.output_dir / "smallwood_404_observations_2016_2025.csv"
    with raw_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    results: list[dict[str, object]] = []
    for field in fields:
        if field in IDENTIFIER_FIELDS or field in CATEGORICAL_FIELDS:
            continue
        values = numeric_values(rows, field)
        if not values.size:
            continue
        results.append(
            {
                "field": field,
                "p90": float(np.percentile(values, 90, method="linear")),
                "count": int(values.size),
                "missing_count": int(len(rows) - values.size),
                "minimum": float(values.min()),
                "maximum": float(values.max()),
                "mean": float(values.mean()),
                "interpretation_note": (
                    "Circular direction: linear P90 is reported as requested but is not "
                    "a directional extreme."
                    if field in CIRCULAR_FIELDS
                    else ""
                ),
            }
        )

    result_path = args.output_dir / "smallwood_404_field_p90_2016_2025.csv"
    with result_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)

    dates = sorted(row["DATE_TIME"] for row in rows if row.get("DATE_TIME"))
    coverage = {
        "station_code": args.station_code,
        "station_name": args.station_name,
        "requested_years": years,
        "first_observation": dates[0],
        "last_observation": dates[-1],
        "observation_rows": len(rows),
        "rows_by_year": {str(year): len(by_year[year]) for year in years},
        "percentile": 90,
        "percentile_method": "NumPy linear interpolation",
        "calculation": "Each numeric measurement field independently over all non-missing station observations.",
        "excluded_fields": sorted(IDENTIFIER_FIELDS | CATEGORICAL_FIELDS),
        "source": BASE_URL.replace("{year}", "YYYY"),
    }
    (args.output_dir / "coverage_and_method.json").write_text(
        json.dumps(coverage, indent=2) + "\n", encoding="utf-8"
    )
    print(f"wrote {result_path} ({len(results)} numeric fields)", flush=True)


if __name__ == "__main__":
    main()
