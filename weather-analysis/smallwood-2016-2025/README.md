# Smallwood station 404 — field-by-field P90, 2016–2025

This analysis uses BC Wildfire Service Weather Datamart observations for the
ten complete calendar years from 1 January 2016 through 31 December 2025. Each
numeric measurement field is treated independently: missing values are removed
for that field, and NumPy's linear percentile estimator is applied to all
remaining values.

## Core results

| Field | P90 | Valid observations | Typical unit / meaning |
|---|---:|---:|---|
| HOURLY_PRECIPITATION | 0.0000 | 87,506 | mm in the hourly record |
| HOURLY_TEMPERATURE | 21.5000 | 87,505 | °C |
| HOURLY_RELATIVE_HUMIDITY | 98.0000 | 87,506 | % |
| HOURLY_WIND_SPEED | 8.2000 | 87,506 | km/h |
| HOURLY_WIND_DIRECTION | 331.0000 | 87,506 | degrees from north; circular caveat below |
| HOURLY_WIND_GUST | 19.5000 | 80,195 | km/h |
| HOURLY_FINE_FUEL_MOISTURE_CODE | 91.8130 | 74,909 | unitless index |
| HOURLY_INITIAL_SPREAD_INDEX | 7.1250 | 74,909 | unitless index |
| HOURLY_FIRE_WEATHER_INDEX | 24.7042 | 73,139 | unitless index |
| PRECIPITATION | 6.6000 | 3,649 | daily precipitation, mm |
| FINE_FUEL_MOISTURE_CODE | 93.4914 | 2,497 | daily noon code |
| INITIAL_SPREAD_INDEX | 11.2963 | 2,492 | daily noon index |
| FIRE_WEATHER_INDEX | 35.1526 | 2,492 | daily noon index |
| DUFF_MOISTURE_CODE | 111.9242 | 2,497 | daily noon code |
| DROUGHT_CODE | 570.3564 | 2,497 | daily noon code |
| BUILDUP_INDEX | 140.8289 | 2,492 | daily noon index |

The complete result file also reports auxiliary precipitation, snow, and solar
sensor fields, plus valid and missing counts, minima, maxima, and means.

## Interpretation notes

- This is a true field-by-field calculation, not the weather from a single day
  chosen because its FWI was near P90.
- Hourly fields use hourly observations. Daily fire-danger fields use their own
  non-missing, generally once-daily records, so their sample counts differ.
- A conventional linear P90 for wind direction is included because it was
  requested for every numeric field. Direction is circular, so `331°` is not a
  meaningful "extreme" in the same sense as temperature or wind speed.
- P90 relative humidity is a high-humidity value. For adverse fire-weather
  scenario construction, low humidity is normally represented by a lower-tail
  percentile rather than RH P90.
- Missing observations are not imputed. There are 87,536 unique station-hour
  rows versus 87,672 possible hours over the ten calendar years (99.84%).

## Files

- `smallwood_404_field_p90_2016_2025.csv`: full field-level results.
- `smallwood_404_summer_adverse_p90_2016_2025.csv`: June–August
  adverse-tail results, using P10 where lower values worsen fire conditions.
- `smallwood_404_observations_2016_2025.csv`: source rows filtered to station 404.
- `coverage_and_method.json`: coverage and calculation metadata.
- `../../calculate_smallwood_weather_p90.py`: reproducible downloader and calculation.
- `../../calculate_smallwood_summer_adverse_p90.py`: reproducible summer-tail calculation.

Source: [BC Wildfire Active Weather Stations and Data](https://catalogue.data.gov.bc.ca/dataset/c16867a3-a7ac-4c07-9a3e-0325e66e29c0),
published through the BCWS Weather Datamart.
