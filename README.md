# Smallwood weather percentiles, 2016–2025

Field-by-field weather percentiles calculated from BC Wildfire Service
Smallwood station 404 observations for the ten complete calendar years from
2016 through 2025.

## Results

- [Complete field-level P90 results](weather-analysis/smallwood-2016-2025/smallwood_404_field_p90_2016_2025.csv)
- [June–August adverse-tail results](weather-analysis/smallwood-2016-2025/smallwood_404_summer_adverse_p90_2016_2025.csv)
- [Method, interpretation, and headline values](weather-analysis/smallwood-2016-2025/README.md)
- [Coverage metadata](weather-analysis/smallwood-2016-2025/coverage_and_method.json)
- [Filtered source observations](weather-analysis/smallwood-2016-2025/smallwood_404_observations_2016_2025.csv)

The all-year output calculates P90 independently for each numeric field. The
summer adverse-tail output uses P90 where high values worsen fire conditions
and P10 for relative humidity, precipitation, and snow, where low values are
more adverse. Wind direction is circular and is explicitly flagged as not
severity ordered.

## Reproduce

Requires Python 3 with NumPy and pandas installed, plus `curl` for downloading
the BCWS annual and daily archives.

```bash
python3 calculate_smallwood_weather_p90.py
python3 calculate_smallwood_summer_adverse_p90.py
```

Source: [BC Wildfire Active Weather Stations and Data](https://catalogue.data.gov.bc.ca/dataset/c16867a3-a7ac-4c07-9a3e-0325e66e29c0),
published through the BCWS Weather Datamart.

## Scope

These are independent distribution summaries, not observations that occurred
simultaneously. Combining every adverse percentile into one row creates a
synthetic scenario and should be labelled accordingly.
