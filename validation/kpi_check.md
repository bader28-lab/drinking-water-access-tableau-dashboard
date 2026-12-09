# KPI check

Recomputed from `data/` by `validation/check_kpis.py`. Reference year: 2016.

## World view

| Indicator | Value |
|---|---|
| Countries in the water file | 192 |
| Countries matched with a FAO population | 192 |
| World population | 7.42 billion |
| Basic access, population weighted | 89.2% |
| People without basic access | 802 million |
| WASH deaths (all countries in the mortality file) | 870,366 |

## Basic access over time, population weighted

| Year | Urban | Rural | Total |
|---|---|---|---|
| 2000 | 95.2% | 68.6% | 80.5% |
| 2017 | 96.4% | 81.1% | 89.6% |

## Regional view (WHO regions)

Access columns are simple means of country rates, as in the dashboard. The WASH death rate is total deaths over the population of countries with data.

| Region | Basic access, urban | Basic access, rural | Gap (pts) | WASH deaths | Deaths per 100k |
|---|---|---|---|---|---|
| Africa | 85.1% | 52.7% | 32.4 | 467,629 | 46.3 |
| Americas | 98.2% | 87.9% | 10.3 | 11,387 | 1.2 |
| Eastern Mediterranean | 92.1% | 73.8% | 18.3 | 70,509 | 10.5 |
| Europe | 98.4% | 96.9% | 1.6 | 2,722 | 0.3 |
| South-East Asia | 96.2% | 88.4% | 7.8 | 299,564 | 15.4 |
| Western Pacific | 96.8% | 84.3% | 12.4 | 18,554 | 1.0 |

## Service creation shortlist, Africa

Top 5 by rural people without basic access, with no stability threshold (slider at -3.5).

| Country | Rural people without basic access | WASH deaths per 100k | Political stability | GDP per capita (US$) | Density (per km²) |
|---|---|---|---|---|---|
| Ethiopia | 57.4 M | 43.7 | -1.62 | 642 | 95 |
| Nigeria | 43.6 M | 68.6 | -1.88 | 2,070 | 215 |
| Democratic Republic of the Congo | 34.4 M | 59.8 | -2.23 | 460 | 37 |
| United Republic of Tanzania | 22.3 M | 38.4 | -0.44 | 953 | 61 |
| Uganda | 19.3 M | 31.6 | -0.72 | 753 | 193 |

## Stability slider, service creation, Africa

| Minimum stability | Top country | Rural people without access |
|---|---|---|
| -3.5 | Ethiopia | 57.4 M |
| -1.5 | United Republic of Tanzania | 22.3 M |
| -1.0 | United Republic of Tanzania | 22.3 M |
| -0.5 | United Republic of Tanzania | 22.3 M |
| 0.0 | Zambia | 5.6 M |

## Modernisation and consulting, Africa

Countries with safely managed data: 7 of 47.

| Modernisation: largest gap (basic minus safely managed) | Gap (pts) |
|---|---|
| Nigeria | 50.1 |
| Sierra Leone | 50.0 |
| Ghana | 45.7 |
| Uganda | 40.7 |
| Côte d'Ivoire | 36.4 |

Countries with political stability of 0 or more: 9 of 47.

| Consulting: stable countries, lowest efficiency first | Efficiency score | Stability |
|---|---|---|
| Benin | 38.8 | 0.00 |
| Zambia | 40.9 | 0.14 |
| Comoros | 47.4 | 0.04 |
| Namibia | 59.1 | 0.71 |
| Sao Tome and Principe | 64.9 | 0.22 |
| Botswana | 67.2 | 0.99 |
| Cabo Verde | 75.6 | 0.89 |
| Mauritius | 94.9 | 1.01 |
| Seychelles | 96.4 | 0.73 |
