# Drinking Water Access: Where Should an NGO Invest?

**802 million people still had no basic drinking water service in 2016. With one grant, one area of expertise and one country to choose, where would an NGO have the most impact?** An interactive Tableau dashboard that takes the reader from the world view to a country shortlist, with a political risk slider that changes the recommendation.

### Open online: [Presentation](https://bader.page/drinking-water-access-tableau-dashboard/) &nbsp;·&nbsp; [Live dashboard](https://bader.page/drinking-water-access-tableau-dashboard/dashboard.html)

[![Recommendation page: the stability slider changes the priority country](images/stability_slider.gif)](https://public.tableau.com/app/profile/bader.b./viz/P10_DWFA_FR/Home)

**[Open the dashboard on Tableau Public](https://public.tableau.com/app/profile/bader.b./viz/P10_DWFA_FR/Home)** · [Guided Story](https://public.tableau.com/app/profile/bader.b./viz/P10_DWFA_FR/DWFAStory) · Project 10 of the OpenClassrooms Data Analyst program · The dashboard and the slides are in French.

## Business context

Drinking Water For All (DWFA) is an NGO (fictional case) with three areas of expertise: **creating** drinking water services, **modernising** existing ones, and **consulting** governments on their water policy. It has applied for a grant. If the grant is approved, DWFA will invest in **one** area, in a country still to be chosen.

The mission head asked for a dashboard to identify the countries that struggle with access to drinking water, and those where efforts should be focused. The kickoff meeting set the frame:

- **Three views**: world, continent, country, with consistent figures between them.
- **One chart per area of expertise**, crossing two indicators (so a scatter plot): access against urbanisation, basic against safely managed water, water policy efficiency against political stability.
- **A filter to exclude countries too unstable** for a lasting project, which the user can change.
- **A blue palette** (the colour of water), an accessible dashboard, and a framing document with a blueprint before building.

## Key results

Reference year 2016, the only year with WASH mortality data. Every figure is recomputed from the raw files by [`validation/check_kpis.py`](validation/check_kpis.py) ([output](validation/kpi_check.md)) and matches the dashboard.

- **Access is progressing, mostly in rural areas.** Population weighted basic access went from 80.5% in 2000 to 89.6% in 2017. Rural access rose from 68.6% to 81.1%, while urban access stayed around 95 to 96%.
- **The Africa region concentrates the problem.** It has the lowest rural access (52.7% on average), the widest urban to rural gap (32 points) and **54% of the world's WASH deaths** (467,629 of 870,366), at 46.3 deaths per 100,000 people, three times the rate of South-East Asia.
- **The recommended area is service creation in rural areas.** The countries with the weakest access also have the highest WASH mortality, and their populations are mostly rural. The need is measured in people, not in percent: Ethiopia has **57.4 million** rural inhabitants without basic access.
- **The priority country depends on the political risk DWFA accepts.** With no stability threshold, it is Ethiopia (stability -1.62). From a threshold of -1.5, it becomes Tanzania: 22.3 million rural people without access, a more stable government (-0.44) and a higher GDP per capita (953 US$ against 642), so a better capacity to co-finance and maintain the network. At a threshold of 0, the priority becomes Zambia, with 5.6 million.
- **Modernisation cannot be ranked reliably in Africa.** Only 7 of the 47 countries report safely managed water. Where they do, up to half of the population has a basic source but no safely managed water (Nigeria, 50 points).
- **Consulting has a limited reach.** Only 9 African countries have a stability index of 0 or more, and the most stable ones already have efficient water policies (Mauritius and Seychelles score above 94 out of 100).

## Dashboard

Six pages, a Story that walks through them in order, and a data quality page.

| Page | Question it answers | Content |
|---|---|---|
| Accueil | What is the ask, and what is the answer? | The three areas of expertise, the recommendation in one sentence, definitions, how to use the filters |
| Monde | How far is the world from universal access? | Four KPIs, world map, urban and rural share, population weighted trend 2000 to 2017 |
| Régions | Which region lags behind? | Box plot by WHO region (one point per country), urban against rural access, population structure, WASH deaths in number and rate |
| Opportunités | Which countries fit each area of expertise? | The three scatter plots from the brief, with average lines as quadrants, and the modernisation gap ranked |
| Pays | What does a candidate country look like? | Country profile (including GDP per capita and density), access by area over time, urban and rural population |
| Recommandation | Where should DWFA invest? | Top 5 per area, a finding per area, the recommended area, and a banner that names the priority country for the chosen stability threshold. PDF export |

![World view](images/02_world.png)

<details>
<summary>Other pages</summary>

![Home](images/01_home.png)
![Regional view](images/03_regions.png)
![Opportunities](images/05_opportunities.png)
![Country profile](images/04_country.png)
![Recommendation](images/06_recommendation.png)
![Data quality checks](images/07_data_quality_checks.png)

</details>

## Data

| Source | Content | Grain |
|---|---|---|
| WHO Global Health Observatory | Basic and safely managed drinking water (%), 2000 to 2017 | Country, year, urban / rural / total |
| WHO Global Health Observatory | WASH mortality (deaths and rate per 100,000), 2016 | Country, sex |
| FAOSTAT | Population (in thousands), 2000 to 2018 | Country, year, urban / rural / sex |
| FAOSTAT | Political stability index, 2000 to 2018 | Country, year |
| WHO | Regions | Country |
| World Bank API (added) | GDP per capita, land area, density | Country, year |

The data provided for the case study is in [`data/raw/`](data/raw), and the World Bank data, raw and prepared, in [`data/external/`](data/external). Details, coverage and known gaps: [`data/README.md`](data/README.md).

## Approach

```mermaid
flowchart LR
    W[Water access, WHO] ===|left join on Country| R[WHO regions]
    W -.-|relation Country + Year| P[Population, FAO]
    W -.-|relation Country + Year| M[WASH mortality, WHO]
    W -.-|relation Country + Year| S[Political stability, FAO]
    W -.-|relation Country + Year| B[World Bank]
```

| Decision | Why |
|---|---|
| **One join, four relations** | The water file and the region file share the same grain (one region per country), so a left join adds a column without duplicating anything. The other files have different grains: mortality exists for one year, population is split by area and by sex. A join would have duplicated rows and inflated totals, so they are linked by Tableau relations on country and year |
| **Country names harmonised in the relation** | FAO's "China" is an aggregate of mainland China, Hong Kong, Macao and Taiwan. Matched to WHO's "China", it would have added about 31 million people. It is renamed so that it matches nothing, and "China, mainland" becomes "China" |
| **Population weighted averages with LOD expressions** | A simple average gives Tuvalu the same weight as India. `{FIXED [Country], [Year] : ...}` computes each country's figure once, whatever the view, and countries without data leave the denominator instead of counting as zero |
| **2016 as reference year** | The only year where every indicator exists, mortality included. Time series keep 2000 to 2017 |
| **Rural need counted in people** | A rate says how bad access is; a number of people says how big the project is. The service creation ranking uses rural people without basic access |
| **Efficiency score on a log scale** | The brief defines an efficient policy as good access and low mortality. Each counts for half, as the brief sets no priority. Mortality is log transformed: a few extreme countries would otherwise squeeze all the others at the top of the scale |
| **Stability as a slider, not a fixed cut** | The acceptable political risk is DWFA's decision, not the analyst's. The slider (step 0.25) filters the scatter plots and the shortlists, and the banner names the priority country for the chosen threshold: it is computed, not typed in |
| **WHO regions as the continental view** | They come with the data, and a water sector NGO works with this split. The dashboard says that they are not continents (Morocco and Egypt are in Eastern Mediterranean) |
| **GDP shown, not scored** | GDP per capita appears in the country profile and the shortlists, to judge the capacity to co-finance and maintain a network. Adding it to the score would have mixed need and capacity in one number |
| **A data quality page** | Missing values per year and indicator, country harmonisation and population totals are checked in a dedicated page, hidden from the menu but kept in the workbook |

All the calculated fields, with their formulas and the reason for each, are in [`dashboard/calculated_fields.md`](dashboard/calculated_fields.md).

**Accessibility and performance.** A blue sequential palette for values and Tableau's colour blind palette for the six regions; values written on the charts, so that no information depends on colour alone; explicit titles with the active filters, and tooltips. Data is loaded as an extract, relations avoid a large joined table, and weighted figures are computed once per country and year.

**From blueprint to dashboard.** The framing document listed ten user needs, each with its measures, chart type and view (see the [presentation](docs/presentation_fr.pdf), slides 8 and 9). The dashboard then grew from three views to six pages: the scatter plots moved to a dedicated Opportunities page, the world view kept a single world curve instead of one per region, and a Recommendation page was added to lead the reader to a decision.

## What this repository adds

The presentation given at the defence focused on the method (constraints, data model, preprocessing) and left the results to the live demo. This repository adds two things: the findings written as messages for DWFA, each with its figure, its meaning and its limit (see Key results), and an independent Python check of every figure quoted.

## Skills

- Turn a client brief and a meeting report into views, indicators and a blueprint
- Model data with mixed grains: choose between joins and relations
- Write LOD expressions for population weighted figures that stay right at every level of detail
- Design a composite score and justify its weights and scale
- Build a decision tool with parameters, rankings and dynamic text, without hard coded results
- Tell a story with a Tableau Story, from context to recommendation
- Check the dashboard's figures independently in Python

## Tech stack

| Tool | Use |
|---|---|
| Tableau Desktop (Public Edition) | Data model, calculated fields, LOD expressions, parameters, dashboards, Story |
| Tableau Public | Publication and sharing |
| Python, pandas | World Bank data preparation, independent check of the dashboard figures |
| World Bank API | GDP per capita, land area and density |

## Repository structure

```
├── dashboard/
│   ├── dwfa_drinking_water_dashboard.twbx   Tableau workbook, data included (French)
│   └── calculated_fields.md                  Data model and every calculated field
├── data/
│   ├── raw/                  Case study data (WHO, FAO) and data dictionary
│   ├── external/             World Bank data: raw JSON, preparation script, prepared CSV
│   └── README.md             Sources, grain, coverage, known gaps
├── validation/
│   ├── check_kpis.py         Recomputes the dashboard figures from the raw files
│   └── kpi_check.md          Output of the script
├── docs/
│   └── presentation_fr.pdf   Presentation: brief, constraints, data model, preprocessing, blueprint
├── images/                   Captures of the dashboard pages
└── requirements.txt
```

## How to reproduce

**Dashboard:** open the [Tableau Public version](https://public.tableau.com/app/profile/bader.b./viz/P10_DWFA_FR/Home), or open `dashboard/dwfa_drinking_water_dashboard.twbx` in Tableau Desktop or the free Tableau Public app. The data is embedded in the workbook.

**Figures:**

```bash
pip install -r requirements.txt
python data/external/prepare_world_bank.py   # rebuilds the World Bank CSV from the raw JSON
python validation/check_kpis.py              # writes validation/kpi_check.md
```

## Limitations

- **Old data.** Access stops in 2017 and mortality exists for 2016 only. The latest WHO/UNICEF JMP release should replace it before any decision.
- **WASH mortality mixes water, sanitation and hygiene.** It cannot isolate the effect of drinking water alone.
- **Regional averages are not weighted.** On the regional view, access rates are simple means of country rates, as stated on the page. The world view is weighted.
- **Safely managed data is scarce in Africa** (7 countries of 47), so the modernisation ranking only covers countries that report it.
- **The efficiency score is a choice.** Equal weights and a log scale are argued, not derived from the data. Another weighting would change the consulting ranking.
- **The shortlist is a starting point.** Field teams and local partners would need to confirm it, and the cost of a project per person reached is missing from the data.

## Privacy and licence

The data describes countries. It contains no personal data. The meeting report and the template provided by OpenClassrooms are not published.

The MIT licence covers the code and the documentation. The data belongs to its sources: WHO, FAO, and the World Bank (CC BY 4.0).

## Author

**Bader B.**, Data Analyst in training at OpenClassrooms · [bader.page](https://bader.page) · [LinkedIn](https://www.linkedin.com/in/bader-b-2340a13b6/)
