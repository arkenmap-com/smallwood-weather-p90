#!/usr/bin/env python3
"""Calculate adverse-tail summer percentiles for Smallwood station weather."""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
import pandas as pd


INPUT = Path(
    "weather-analysis/smallwood-2016-2025/"
    "smallwood_404_observations_2016_2025.csv"
)
OUTPUT = Path(
    "weather-analysis/smallwood-2016-2025/"
    "smallwood_404_summer_adverse_p90_2016_2025.csv"
)

EXCLUDED = {
    "STATION_CODE",
    "STATION_NAME",
    "DATE_TIME",
    "DANGER_RATING",
    "SNOW_DEPTH_QUALITY",
    "PRECIP_PLUVIO1_STATUS",
    "PRECIP_PLUVIO2_STATUS",
    "PRECIP_RIT_STATUS",
}
LOWER_IS_WORSE = {
    "HOURLY_PRECIPITATION",
    "HOURLY_RELATIVE_HUMIDITY",
    "PRECIPITATION",
    "RN_1_PLUVIO1",
    "SNOW_DEPTH",
    "PRECIP_PLUVIO1_TOTAL",
    "RN_1_PLUVIO2",
    "PRECIP_PLUVIO2_TOTAL",
    "RN_1_RIT",
    "PRECIP_RIT_TOTAL",
    "PRECIP_RGT",
}
CIRCULAR = {"HOURLY_WIND_DIRECTION"}


def main() -> None:
    data = pd.read_csv(INPUT, dtype={"DATE_TIME": str})
    timestamp = pd.to_datetime(data["DATE_TIME"], format="%Y%m%d%H")
    summer = data[timestamp.dt.month.isin([6, 7, 8])].copy()

    results: list[dict[str, object]] = []
    for field in data.columns:
        if field in EXCLUDED:
            continue
        values = pd.to_numeric(summer[field], errors="coerce").dropna().to_numpy()
        if not len(values):
            continue
        if field in CIRCULAR:
            percentile = 90
            tail = "not severity ordered"
            note = "Direction is circular; linear P90 is not a worst-fire threshold."
        elif field in LOWER_IS_WORSE:
            percentile = 10
            tail = "lower"
            note = "P10 used so the result represents the adverse (dry/low) tail."
        else:
            percentile = 90
            tail = "upper"
            note = "P90 used for the adverse high tail."
        results.append(
            {
                "field": field,
                "adverse_percentile": f"P{percentile}",
                "value": float(np.percentile(values, percentile, method="linear")),
                "tail": tail,
                "valid_summer_observations": int(len(values)),
                "missing_summer_observations": int(len(summer) - len(values)),
                "note": note,
            }
        )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)

    print(f"summer station-hour rows: {len(summer):,}")
    print(f"wrote {OUTPUT} ({len(results)} fields)")


if __name__ == "__main__":
    main()
