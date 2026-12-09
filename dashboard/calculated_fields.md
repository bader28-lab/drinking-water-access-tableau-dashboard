# Data model and calculated fields

The workbook is in French, so field names are given as they appear in Tableau, with an English description. Only fields used by a worksheet are listed.

## Data model

```mermaid
flowchart LR
    W[Water access, WHO] ===|left join on Country| R[WHO regions]
    W -.-|relation Country + Year| P[Population, FAO]
    W -.-|relation Country + Year| M[WASH mortality, WHO]
    W -.-|relation Country + Year| S[Political stability, FAO]
    W -.-|relation Country + Year| B[World Bank]
```

| Table | Grain | Link | Why |
|---|---|---|---|
| Water access (WHO) | Country, year, area (Total / Urban / Rural) | Base table | Holds the three domains' core indicators |
| WHO regions | Country | **Left join** | Same country grain, one region per country: a join adds a column without duplicating rows |
| Population (FAO) | Country, year, area or sex | Relation | Five granularities per country and year: a join would multiply the water rows |
| WASH mortality (WHO) | Country, sex, 2016 only | Relation | One year only: a join would drop or duplicate rows |
| Political stability (FAO) | Country, year | Relation | Different year coverage (2000, then 2002 to 2018) |
| World Bank | Country, year | Relation | External data, added later, kept separate |

**Country names are harmonised in the relation clause**, so that FAO names match WHO names:

```
CASE [Country (Population.csv)]
WHEN "China, mainland" THEN "China"
WHEN "China" THEN "China (FAO aggregate)"
WHEN "North Macedonia" THEN "Republic of North Macedonia"
ELSE [Country (Population.csv)]
END
```

FAO's "China" is an aggregate of mainland China, Hong Kong, Macao and Taiwan. Matching it to WHO's "China" would have added about 31 million people and double counted Hong Kong and Macao. It is renamed so that it matches nothing. World Bank names are aligned upstream, by ISO3 code, in [`data/external/prepare_world_bank.py`](../data/external/prepare_world_bank.py).

## 1. Units and granularity

FAO population is in thousands, and each source mixes several granularities in one column. These fields isolate one granularity and convert to people.

| Field | Formula |
|---|---|
| `Population totale` | `IF [Granularity (Population.csv)] = "Total" THEN [Population] * 1000 END` |
| `Population urbaine` | `IF [Granularity (Population.csv)] = "Urban" THEN [Population] * 1000 END` |
| `Population rurale` | `IF [Granularity (Population.csv)] = "Rural" THEN [Population] * 1000 END` |
| `Taux de mortalité (pour 100k)` | `IF [Granularity (MortalityRateAttributedToWater.csv)] = "Total" THEN [Mortality rate attributed to exposure to unsafe WASH services] END` |
| `Accès élémentaire total (%)` | `IF [Granularity] = "Total" THEN [Population using at least basic drinking-water services (%)] END` |

## 2. Population weighted aggregates (LOD)

A world or regional average of country rates gives Tuvalu the same weight as India. These fields weight each country by its population. The `FIXED [Country], [Year]` expression computes each country's figure once, whatever the level of detail of the view, then the outer `SUM` adds the countries up. Countries without a rate are removed from the denominator instead of being counted as zero.

**Basic access, population weighted** (`Accès élémentaire (% pondéré)`)

```
(SUM(IF [Granularity] = "Total"
     THEN {FIXED [Country], [Year] : AVG([Accès élémentaire total (%)]) * SUM([Population totale])}
     END)
 / SUM(IF [Granularity] = "Total"
     THEN {FIXED [Country], [Year] : IF NOT ISNULL(AVG([Accès élémentaire total (%)])) THEN SUM([Population totale]) END}
     END)) / 100
```

**People without basic access** (`Personnes sans accès élémentaire`)

```
SUM(IF [Granularity] = "Total"
    THEN {FIXED [Country], [Year] : (1 - AVG([Accès élémentaire total (%)]) / 100) * SUM([Population totale])}
    END)
```

**World basic access by area** (`Accès élémentaire mondial par zone`): the same weighting, where each area is weighted by its own population (urban rate by urban population, rural rate by rural population).

```
SUM({FIXED [Country], [Year], [Granularity] :
     AVG([Population using at least basic drinking-water services (%)])
     * (CASE MIN([Granularity]) WHEN "Urban" THEN SUM([Population urbaine])
                                WHEN "Rural" THEN SUM([Population rurale])
                                ELSE SUM([Population totale]) END)})
/ SUM({FIXED [Country], [Year], [Granularity] :
     IF NOT ISNULL(AVG([Population using at least basic drinking-water services (%)]))
     THEN (CASE MIN([Granularity]) WHEN "Urban" THEN SUM([Population urbaine])
                                   WHEN "Rural" THEN SUM([Population rurale])
                                   ELSE SUM([Population totale]) END) END}) / 100
```

**WASH death rate per 100,000** (`Taux de décès WASH (pour 100k)`): total deaths over the population of countries that have mortality data.

```
SUM([WASH deaths])
/ SUM(IF [Granularity] = "Total"
      THEN {FIXED [Country], [Year] : IF NOT ISNULL(SUM([WASH deaths])) THEN SUM([Population totale]) END}
      END) * 100000
```

| Field | Formula |
|---|---|
| `Population mondiale` | `SUM(IF [Granularity] = "Total" THEN {FIXED [Country], [Year] : SUM([Population totale])} END)` |
| `Population urbaine mondiale` | Same, with `[Population urbaine]` |
| `Population rurale mondiale` | Same, with `[Population rurale]` |
| `Part urbaine` | `[Population urbaine mondiale] / ([Population urbaine mondiale] + [Population rurale mondiale])` |
| `Part rurale` | `[Population rurale mondiale] / ([Population urbaine mondiale] + [Population rurale mondiale])` |
| `Décès WASH (OMS)` | `SUM([WASH deaths])` |
| `Décès WASH 2016` | `MAX({FIXED : SUM([WASH deaths])})`, so the KPI does not follow the Year filter (mortality exists for 2016 only) |

## 3. The three areas of expertise

One indicator pair per area, as set in the kickoff meeting.

| Area | Field | Formula |
|---|---|---|
| Service creation | `Taux de population urbaine` | `SUM([Population urbaine]) / (SUM([Population urbaine]) + SUM([Population rurale]))` |
| Modernisation | `Écart de modernisation (pts)` | `AVG([...basic (%)]) - AVG([...safely managed (%)])` |
| Consulting | `Efficacité politique de l'eau` | See below |
| All three | `Stabilité suffisante` | `AVG([Political_Stability]) >= [Stabilité minimale]`, filter on the scatter plots, the shortlists and the banner |

**Water policy efficiency score** (0 to 100)

```
100 * (  0.5 * AVG([Population using at least basic drinking-water services (%)]) / 100
       + 0.5 * (1 - LN(1 + AVG([Taux de mortalité (pour 100k)]))
                  / LN(1 + MAX({FIXED : MAX([Taux de mortalité (pour 100k)])}))) )
```

The brief defines an efficient policy as low mortality and good access. Both count for half, since the brief gives no priority between them. Mortality goes through a logarithm: the distribution is very skewed, and on a linear scale a few countries with extreme rates would squeeze every other country into the top of the scale. `LN(1 + x)` keeps zero at zero, and dividing by the log of the maximum puts the term between 0 and 1.

## 4. Recommendation shortlists

| Field | Formula | Role |
|---|---|---|
| `Ruraux sans accès (M)` | `SUM(IF [Granularity] = "Total" THEN {FIXED [Country], [Year] : (1 - AVG(IF [Granularity] = "Rural" THEN [...basic (%)] END) / 100) * SUM([Population rurale])} END) / 1000000` | Service creation need, in people rather than in percent |
| `Rang création de services` | `RANK([Ruraux sans accès (M)])` | Top 5 by rural people without basic access |
| `Rang modernisation` | `RANK([Écart (pts)])` | Top 5 by modernisation gap, countries with data |
| `Rang consulting` | `RANK([Score d'efficacité], 'asc')` | Stable countries, least efficient policy first |

The three rankings react to the `Stabilité minimale` parameter, and so does the banner that names the priority country.

## 5. Interaction and display

| Field | Formula | Role |
|---|---|---|
| `Stabilité minimale` | Parameter, -3.5 to 2, step 0.25 | Political risk accepted by DWFA |
| `Stabilité minimale (curseur)` | `MIN([Stabilité minimale])` | Writes the chosen threshold into the recommendation banner |
| `Région mise en avant` | Parameter, default "Africa" | Region highlighted on the regional view |
| `Région en couleur` | `IF [REGION (DISPLAY)] = [Région mise en avant] THEN [REGION (DISPLAY)] ELSE "Autres régions" END` | Chosen region in blue, others in grey |
| `Jitter` | `((ASCII([Country]) * 7 + ASCII(MID([Country], 2, 1)) * 13 + LEN([Country]) * 31) % 100) / 100` | Spreads the box plot points vertically. Built from the country name, so each country keeps the same position at every refresh, unlike `RANDOM()` |
