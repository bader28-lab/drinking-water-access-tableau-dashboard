# Data

## Provided data (`raw/`)

Five CSV files provided by OpenClassrooms for the case study, with their data dictionary (`data_dictionary.xlsx`, in French). The files are unchanged: every transformation happens in Tableau and is documented in [`dashboard/calculated_fields.md`](../dashboard/calculated_fields.md).

| File | Source | Grain | Years | Countries | Rows |
|---|---|---|---|---|---|
| `BasicAndSafelyManagedDrinkingWaterServices.csv` | WHO Global Health Observatory (SDG 6.1.1, WHO/UNICEF JMP) | Country, year, area (Total, Urban, Rural) | 2000 to 2017 | 194 | 10,476 |
| `MortalityRateAttributedToWater.csv` | WHO Global Health Observatory (SDG 3.9.2, deaths per 100,000) | Country, sex (Total, Male, Female) | 2016 only | 183 | 549 |
| `PoliticalStability.csv` | FAOSTAT (World Bank governance indicator, about -2.5 to +2.5) | Country, year | 2000, 2002 to 2018 | 200 | 3,526 |
| `Population.csv` | FAOSTAT, **in thousands** | Country, year, area or sex | 2000 to 2018 | 239 | 20,914 |
| `RegionCountry.csv` | WHO regions | Country | | 194 | 194 |

Points to know before using them:

- **Country names differ between WHO and FAO.** FAO lists "China" (an aggregate including Hong Kong, Macao and Taiwan) as well as "China, mainland". The aggregate is excluded, see the data model.
- **Mortality exists for 2016 only**, which makes 2016 the reference year for every snapshot view.
- **Safely managed water is often missing**: it is available for 98 countries at most in a given year, and for only 7 of the 47 countries of the Africa region in 2016.
- **WHO regions are not continents.** Morocco and Egypt are in Eastern Mediterranean, Algeria in Africa.
- **Timor-Leste enters the data in 2002**, at its independence, so not every series starts in 2000.

## World Bank data (`external/`)

Added to judge each country's capacity to co-finance and maintain an infrastructure (the brief allows external data).

| File | Content |
|---|---|
| `raw_wb/*.json` | Raw responses of the World Bank API (`api.worldbank.org/v2`), downloaded on 19/11/2026 |
| `WorldBank_GDP_Area.csv` | GDP per capita (current US$), land area (km²) and population density, per country and year, 2000 to 2018 |
| `prepare_world_bank.py` | Builds the CSV from the JSON files: removes regional aggregates, aligns 27 country names on WHO names through their ISO3 code, keeps the 194 countries of the water file |

Coverage: 192 of the 194 countries (Cook Islands and Niue are absent from the World Bank). In 2016, GDP per capita is missing for North Korea, Eritrea and South Sudan.

```bash
python data/external/prepare_world_bank.py
```

The data is published under the World Bank's CC BY 4.0 licence.
