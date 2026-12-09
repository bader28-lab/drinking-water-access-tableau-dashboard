"""Recompute the dashboard's key figures from the raw CSV files.

The Tableau workbook computes its figures with relations and LOD expressions.
This script rebuilds the same logic in pandas, independently, so that every
number quoted in the README can be checked without opening Tableau.

Usage: python validation/check_kpis.py
Output: validation/kpi_check.md
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
EXTERNAL = ROOT / "data" / "external"
OUT = ROOT / "validation" / "kpi_check.md"

REF_YEAR = 2016
BASIC = "Population using at least basic drinking-water services (%)"
SAFE = "Population using safely managed drinking-water services (%)"
MORT = "Mortality rate attributed to exposure to unsafe WASH services"

# Same country harmonisation as the relation clause in the workbook:
# FAO "China" is an aggregate (mainland, Hong Kong, Macao, Taiwan).
FAO_TO_WHO = {
    "China, mainland": "China",
    "China": "China (FAO aggregate)",
    "North Macedonia": "Republic of North Macedonia",
}


def read(name):
    return pd.read_csv(RAW / name, encoding="utf-8-sig")


def load():
    water = read("BasicAndSafelyManagedDrinkingWaterServices.csv")
    regions = read("RegionCountry.csv").rename(
        columns={"REGION (DISPLAY)": "Region", "COUNTRY (DISPLAY)": "Country"}
    )
    water = water.merge(regions, on="Country", how="left")  # the only join

    pop = read("Population.csv")
    pop["Country"] = pop["Country"].replace(FAO_TO_WHO)
    pop["Population"] = pop["Population"] * 1000  # FAO unit: thousands
    pop = pop.pivot_table(
        index=["Country", "Year"], columns="Granularity", values="Population"
    ).reset_index()

    mort = read("MortalityRateAttributedToWater.csv")
    mort = mort[mort["Granularity"] == "Total"][["Country", "Year", MORT, "WASH deaths"]]

    stab = read("PoliticalStability.csv")[["Country", "Year", "Political_Stability"]]
    wb = pd.read_csv(EXTERNAL / "WorldBank_GDP_Area.csv")
    return water, pop, mort, stab, wb


def wide_water(water, year):
    """One row per country for a year: basic and safely managed rates by area."""
    w = water[water["Year"] == year]
    basic = w.pivot_table(index="Country", columns="Granularity", values=BASIC)
    basic.columns = [f"basic_{c.lower()}" for c in basic.columns]
    safe = w[w["Granularity"] == "Total"].set_index("Country")[SAFE].rename("safe_total")
    region = w.drop_duplicates("Country").set_index("Country")["Region"]
    return basic.join(safe).join(region).reset_index()


def weighted(rate, weight):
    """Population weighted mean; countries without a rate leave the denominator."""
    ok = rate.notna() & weight.notna()
    return (rate[ok] * weight[ok]).sum() / weight[ok].sum()


def efficiency_score(basic, mortality, max_mortality):
    """Water policy efficiency, 0 to 100: half basic access, half low WASH
    mortality on a log scale (so a few extreme countries do not flatten the rest).
    The scale is set by the highest mortality rate in the whole file."""
    log_max = np.log1p(max_mortality)
    return 100 * (0.5 * basic / 100 + 0.5 * (1 - np.log1p(mortality) / log_max))


def main():
    water, pop, mort, stab, wb = load()
    lines = ["# KPI check", "", f"Recomputed from `data/` by `validation/check_kpis.py`. Reference year: {REF_YEAR}.", ""]

    def add(label, value):
        lines.append(f"| {label} | {value} |")

    # World view
    c = wide_water(water, REF_YEAR).merge(pop[pop["Year"] == REF_YEAR], on="Country", how="left")
    world_pop = c["Total"].sum()
    without = ((1 - c["basic_total"] / 100) * c["Total"]).sum()
    lines += ["## World view", "", "| Indicator | Value |", "|---|---|"]
    add("Countries in the water file", c["Country"].nunique())
    add("Countries matched with a FAO population", int(c["Total"].notna().sum()))
    add("World population", f"{world_pop / 1e9:.2f} billion")
    add("Basic access, population weighted", f"{weighted(c['basic_total'], c['Total']):.1f}%")
    add("People without basic access", f"{without / 1e6:.0f} million")
    add("WASH deaths (all countries in the mortality file)", f"{mort['WASH deaths'].sum():,.0f}")
    lines.append("")

    # Urban / rural trend (weighted by the population of each area)
    lines += ["## Basic access over time, population weighted", "", "| Year | Urban | Rural | Total |", "|---|---|---|---|"]
    for year in (2000, 2017):
        y = wide_water(water, year).merge(pop[pop["Year"] == year], on="Country", how="left")
        u = weighted(y["basic_urban"], y["Urban"])
        r = weighted(y["basic_rural"], y["Rural"])
        t = weighted(y["basic_total"], y["Total"])
        lines.append(f"| {year} | {u:.1f}% | {r:.1f}% | {t:.1f}% |")
    lines.append("")

    # Regional view
    c = c.merge(mort[mort["Year"] == REF_YEAR], on="Country", how="left")
    lines += [
        "## Regional view (WHO regions)",
        "",
        "Access columns are simple means of country rates, as in the dashboard. "
        "The WASH death rate is total deaths over the population of countries with data.",
        "",
        "| Region | Basic access, urban | Basic access, rural | Gap (pts) | WASH deaths | Deaths per 100k |",
        "|---|---|---|---|---|---|",
    ]
    for region, g in c.groupby("Region"):
        has = g["WASH deaths"].notna()
        rate = g.loc[has, "WASH deaths"].sum() / g.loc[has, "Total"].sum() * 1e5
        u, r = g["basic_urban"].mean(), g["basic_rural"].mean()
        lines.append(
            f"| {region} | {u:.1f}% | {r:.1f}% | {u - r:.1f} | {g['WASH deaths'].sum():,.0f} | {rate:.1f} |"
        )
    lines.append("")

    # Recommendation: service creation, rural people without basic access
    c = c.merge(stab[stab["Year"] == REF_YEAR], on="Country", how="left")
    c = c.merge(wb[wb["Year"] == REF_YEAR].drop(columns="ISO3"), on=["Country", "Year"], how="left")
    c["rural_without_m"] = (1 - c["basic_rural"] / 100) * c["Rural"] / 1e6
    c["efficiency"] = efficiency_score(c["basic_total"], c[MORT], mort[MORT].max())
    c["mod_gap"] = c["basic_total"] - c["safe_total"]
    africa = c[c["Region"] == "Africa"]

    cols = ["Country", "rural_without_m", MORT, "Political_Stability", "GDP per capita (current US$)", "Population density (people per sq. km)"]
    top = africa.sort_values("rural_without_m", ascending=False)[cols].head(5)
    lines += [
        "## Service creation shortlist, Africa",
        "",
        "Top 5 by rural people without basic access, with no stability threshold (slider at -3.5).",
        "",
        "| Country | Rural people without basic access | WASH deaths per 100k | Political stability | GDP per capita (US$) | Density (per km²) |",
        "|---|---|---|---|---|---|",
    ]
    for _, row in top.iterrows():
        lines.append(
            f"| {row['Country']} | {row['rural_without_m']:.1f} M | {row[MORT]:.1f} | "
            f"{row['Political_Stability']:.2f} | {row['GDP per capita (current US$)']:,.0f} | "
            f"{row['Population density (people per sq. km)']:.0f} |"
        )
    lines.append("")

    # Effect of the stability slider on the top country
    lines += ["## Stability slider, service creation, Africa", "", "| Minimum stability | Top country | Rural people without access |", "|---|---|---|"]
    for threshold in (-3.5, -1.5, -1.0, -0.5, 0.0):
        g = africa[africa["Political_Stability"] >= threshold].sort_values("rural_without_m", ascending=False)
        if len(g):
            lines.append(f"| {threshold} | {g.iloc[0]['Country']} | {g.iloc[0]['rural_without_m']:.1f} M |")
    lines.append("")

    # Modernisation and consulting
    mod = africa.dropna(subset=["mod_gap"]).sort_values("mod_gap", ascending=False).head(5)
    lines += [
        "## Modernisation and consulting, Africa",
        "",
        f"Countries with safely managed data: {africa['safe_total'].notna().sum()} of {len(africa)}.",
        "",
        "| Modernisation: largest gap (basic minus safely managed) | Gap (pts) |",
        "|---|---|",
    ]
    lines += [f"| {r['Country']} | {r['mod_gap']:.1f} |" for _, r in mod.iterrows()]
    stable = africa[africa["Political_Stability"] >= 0].sort_values("efficiency")
    lines += [
        "",
        f"Countries with political stability of 0 or more: {len(stable)} of {len(africa)}.",
        "",
        "| Consulting: stable countries, lowest efficiency first | Efficiency score | Stability |",
        "|---|---|---|",
    ]
    lines += [f"| {r['Country']} | {r['efficiency']:.1f} | {r['Political_Stability']:.2f} |" for _, r in stable.iterrows()]
    lines.append("")

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
