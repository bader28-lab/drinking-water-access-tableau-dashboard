"""Build WorldBank_GDP_Area.csv from the raw World Bank API responses.

Input: raw_wb/*.json, downloaded from api.worldbank.org/v2 on 19/11/2026.
Output: WorldBank_GDP_Area.csv, one row per country and year (2000 to 2018),
with country names aligned on the WHO names of the water access file.

Usage: python data/external/prepare_world_bank.py
"""

import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW_WB = HERE / "raw_wb"
WATER = HERE.parent / "raw" / "BasicAndSafelyManagedDrinkingWaterServices.csv"
OUT = HERE / "WorldBank_GDP_Area.csv"

INDICATORS = {
    "NY.GDP.PCAP.CD": "GDP per capita (current US$)",
    "AG.LND.TOTL.K2": "Land area (sq. km)",
    "EN.POP.DNST": "Population density (people per sq. km)",
}

# World Bank name (by ISO3 code) to WHO name used in the water access file
ISO3_TO_WHO = {
    "BHS": "Bahamas",
    "BOL": "Bolivia (Plurinational State of)",
    "COG": "Congo",
    "CIV": "Côte d'Ivoire",
    "PRK": "Democratic People's Republic of Korea",
    "COD": "Democratic Republic of the Congo",
    "EGY": "Egypt",
    "GMB": "Gambia",
    "IRN": "Iran (Islamic Republic of)",
    "KGZ": "Kyrgyzstan",
    "LAO": "Lao People's Democratic Republic",
    "FSM": "Micronesia (Federated States of)",
    "NRU": "Nauru",
    "KOR": "Republic of Korea",
    "MDA": "Republic of Moldova",
    "MKD": "Republic of North Macedonia",
    "KNA": "Saint Kitts and Nevis",
    "LCA": "Saint Lucia",
    "VCT": "Saint Vincent and the Grenadines",
    "SVK": "Slovakia",
    "SOM": "Somalia",
    "TUR": "Turkey",
    "GBR": "United Kingdom of Great Britain and Northern Ireland",
    "TZA": "United Republic of Tanzania",
    "USA": "United States of America",
    "VEN": "Venezuela (Bolivarian Republic of)",
    "YEM": "Yemen",
}


def load_json(name):
    meta, records = json.loads((RAW_WB / name).read_text(encoding="utf-8"))
    return records


def main():
    # Countries only: regional aggregates have the region "Aggregates" (id NA)
    countries = pd.DataFrame(
        {"ISO3": c["id"], "wb_name": c["name"]}
        for c in load_json("countries.json")
        if c["region"]["id"] != "NA"
    )

    frames = []
    for code, label in INDICATORS.items():
        df = pd.DataFrame(
            {"ISO3": r["countryiso3code"], "Year": int(r["date"]), label: r["value"]}
            for r in load_json(f"{code}.json")
        )
        frames.append(df.set_index(["ISO3", "Year"]))
    values = pd.concat(frames, axis=1).reset_index()

    df = countries.merge(values, on="ISO3", how="inner")
    df["Country"] = df["ISO3"].map(ISO3_TO_WHO).fillna(df["wb_name"])

    who_countries = set(pd.read_csv(WATER, encoding="utf-8-sig")["Country"])
    df = df[df["Country"].isin(who_countries) & df["Year"].between(2000, 2018)]

    cols = ["Country", "ISO3", "Year", *INDICATORS.values()]
    df = df[cols].sort_values(["Country", "Year"])
    df.to_csv(OUT, index=False)
    print(f"{OUT.name}: {len(df)} rows, {df['Country'].nunique()} countries")
    missing = sorted(who_countries - set(df["Country"]))
    print("WHO countries absent from the World Bank:", ", ".join(missing))


if __name__ == "__main__":
    main()
