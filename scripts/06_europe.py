"""Chapter 2: Nice compared with Europe, from EUROCONTROL open data.

Reads the EUROCONTROL Performance Review Unit files (free download, see README),
prints the key numbers for Nice and draws two figures:

    docs/img/fig6_europe_classement.png   time flown level below 7,000 ft per arrival, ranking
    docs/img/fig7_trafic_mensuel.png      level time per arrival vs monthly arrivals at Nice

Put the downloaded Excel files in data/eurocontrol/ (they are not committed):
    Vertical_Flight_Efficiency_cdo_cco.xlsx   (required)
    ASMA_Additional_Time.xlsx                 (optional)
    Taxi-Out_Additional_Time.xlsx             (optional)

Usage:
    python scripts/06_europe.py [--year 2025] [--min-arrivals 30000]
"""
from __future__ import annotations

import argparse
import importlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "eurocontrol"
sys.path.insert(0, str(ROOT / "scripts"))
figs = importlib.import_module("04_figures")      # same colours and helpers as the other figures
plt = figs.plt

APT = "LFMN"
COVID_YEARS = [2020, 2021]
MONTHS_FR = ["janv.", "févr.", "mars", "avr.", "mai", "juin",
             "juil.", "août", "sept.", "oct.", "nov.", "déc."]


def read_data_sheet(name: str) -> pd.DataFrame | None:
    """The DATA sheet of one EUROCONTROL file, cached as parquet after the first (slow) read."""
    xlsx, cache = SRC / f"{name}.xlsx", SRC / f"{name}.parquet"
    if cache.exists() and xlsx.exists() and cache.stat().st_mtime > xlsx.stat().st_mtime:
        return pd.read_parquet(cache)
    if not xlsx.exists():
        return None
    df = pd.read_excel(xlsx, sheet_name="DATA", engine="calamine")
    df = df.loc[:, ~df.columns.astype(str).str.startswith("Unnamed")]
    df.to_parquet(cache, index=False)
    return df


def yearly(vfe: pd.DataFrame, year: int) -> pd.DataFrame:
    """One row per airport for one year: level time per arrival and share of CDO flights."""
    y = (vfe[vfe.YEAR == year]
         .groupby(["APT_ICAO", "APT_NAME"], as_index=False)
         .agg(arrivals=("NBR_FLIGHTS_DESCENT", "sum"),
              level_s=("TOT_TIME_LEVEL_SECONDS_DESCENT", "sum"),
              level7_s=("TOT_TIME_LEVEL_SECONDS_DESCENT_BELOW_7000", "sum"),
              cdo=("NBR_CDO_FLIGHTS", "sum"),
              co2_kg=("TOT_DELTA_CO2_KG_DESCENT", "sum")))
    y["level_per_arr"] = y.level_s / y.arrivals
    y["level7_per_arr"] = y.level7_s / y.arrivals
    y["cdo_pct"] = 100 * y.cdo / y.arrivals
    return y


def additional_time(df: pd.DataFrame | None, year: int, airports) -> pd.DataFrame | None:
    """Additional minutes per flight (ASMA or taxi-out) for one year, airports ranked."""
    if df is None:
        return None
    z = (df[(df.YEAR == year) & df.APT_ICAO.isin(airports)]
         .groupby("APT_ICAO", as_index=False)
         .agg(flights=("TOTAL_REF_NB_FL", "sum"), add_min=("TOTAL_ADD_TIME_MIN", "sum")))
    z = z[z.flights > 0]
    z["add_per_flight"] = z.add_min / z.flights
    return z.sort_values("add_per_flight", ascending=False).reset_index(drop=True)


def rank_of(table: pd.DataFrame, apt: str) -> int:
    return int(table.index[table.APT_ICAO == apt][0]) + 1


# --------------------------------------------------------------------------- #
def fig6_ranking(big: pd.DataFrame, year: int, min_arrivals: int, top: int = 20) -> None:
    """Airports with the most time flown level below 7,000 ft per arrival."""
    ranked = big.sort_values("level7_per_arr", ascending=False).reset_index(drop=True)
    shown = ranked.head(top).iloc[::-1]                   # largest at the top of the chart
    rank = rank_of(ranked, APT)

    fig, ax = plt.subplots(figsize=(9, 7.2))
    colors = [figs.ACCENT if a == APT else figs.NEUTRAL for a in shown.APT_ICAO]
    ax.barh(shown.APT_NAME, shown.level7_per_arr, color=colors, height=0.7)
    for y, v in enumerate(shown.level7_per_arr):
        ax.text(v + 1.5, y, f"{figs.fr(v)} s", va="center", fontsize=9.5, color=figs.INK_2)
    ax.set_xlabel("Temps en palier sous 7 000 ft, par arrivée (secondes)")
    ax.grid(axis="y", visible=False)
    title = f"Nice : {rank}ᵉ temps en palier sous 7 000 ft sur {len(ranked)} grands aéroports"
    figs.titles(ax, title,
                f"Année {year}, aéroports d'au moins {figs.fr(min_arrivals)} "
                f"arrivées. Source : EUROCONTROL (Performance Review Unit)")
    figs.save(fig, "fig6_europe_classement.png")


def fig7_monthly(vfe: pd.DataFrame) -> float:
    """At Nice, each month: arrivals vs level time per arrival. Returns the correlation."""
    n = vfe[(vfe.APT_ICAO == APT) & (vfe.YEAR >= 2019)].copy()
    n["level_per_arr"] = n.TOT_TIME_LEVEL_SECONDS_DESCENT / n.NBR_FLIGHTS_DESCENT
    normal = n[~n.YEAR.isin(COVID_YEARS)]
    covid = n[n.YEAR.isin(COVID_YEARS)]
    r = float(np.corrcoef(normal.NBR_FLIGHTS_DESCENT, normal.level_per_arr)[0, 1])

    fig, ax = plt.subplots(figsize=(9, 5.4))
    ax.scatter(covid.NBR_FLIGHTS_DESCENT, covid.level_per_arr, s=34, color=figs.NEUTRAL,
               edgecolor=figs.SURFACE, linewidth=1, label="2020-2021 (Covid)", zorder=2)
    ax.scatter(normal.NBR_FLIGHTS_DESCENT, normal.level_per_arr, s=40, color=figs.ACCENT,
               edgecolor=figs.SURFACE, linewidth=1,
               label=f"{normal.YEAR.min()}-{normal.YEAR.max()}, hors Covid", zorder=3)
    for _, row in normal.loc[[normal.level_per_arr.idxmax(), normal.level_per_arr.idxmin()]].iterrows():
        ax.annotate(f"{MONTHS_FR[int(row.MONTH_NUM) - 1]} {int(row.YEAR)}", (row.NBR_FLIGHTS_DESCENT, row.level_per_arr),
                    xytext=(8, 0), textcoords="offset points", va="center", fontsize=9.5,
                    color=figs.INK_2)
    ax.set_xlabel("Arrivées à Nice dans le mois")
    ax.xaxis.set_major_formatter(lambda x, _: figs.fr(x))
    ax.set_ylabel("Temps en palier en descente, par arrivée (s)")
    ax.legend(loc="lower right", frameon=False, fontsize=10)
    figs.titles(ax, "Plus Nice reçoit d'avions, plus chacun vole en palier",
                f"Un point par mois. Corrélation hors Covid : {figs.fr(r, 2)}. "
                f"Source : EUROCONTROL (Performance Review Unit)")
    figs.save(fig, "fig7_trafic_mensuel.png")
    return r


# --------------------------------------------------------------------------- #
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--year", type=int, default=2025)
    ap.add_argument("--min-arrivals", type=int, default=30_000)
    a = ap.parse_args()

    vfe = read_data_sheet("Vertical_Flight_Efficiency_cdo_cco")
    if vfe is None:
        sys.exit(f"Missing {SRC}/Vertical_Flight_Efficiency_cdo_cco.xlsx (see README).")

    y = yearly(vfe, a.year)
    big = y[y.arrivals >= a.min_arrivals]
    nice = big[big.APT_ICAO == APT].iloc[0]
    by_level = big.sort_values("level_per_arr", ascending=False).reset_index(drop=True)
    by_level7 = big.sort_values("level7_per_arr", ascending=False).reset_index(drop=True)

    print(f"Nice {a.year}, among {len(big)} airports with >= {a.min_arrivals:,} arrivals")
    print(f"  level time per arrival      : {nice.level_per_arr:6.1f} s  (rank {rank_of(by_level, APT)})")
    print(f"  ... below 7,000 ft          : {nice.level7_per_arr:6.1f} s  (rank {rank_of(by_level7, APT)})")
    print(f"  arrivals in continuous desc.: {nice.cdo_pct:6.1f} %")
    print(f"  CO2 attributed to level-offs: {nice.co2_kg / 1000:6.0f} t")
    for label, name in [("ASMA additional time", "ASMA_Additional_Time"),
                        ("taxi-out additional time", "Taxi-Out_Additional_Time")]:
        z = additional_time(read_data_sheet(name), a.year, big.APT_ICAO)
        if z is not None and (z.APT_ICAO == APT).any():
            v = z.loc[z.APT_ICAO == APT, "add_per_flight"].iloc[0]
            print(f"  {label:<28}: {v:6.2f} min (rank {rank_of(z, APT)} of {len(z)})")

    recent = vfe.YEAR >= vfe.YEAR.max() - 2                 # the last three years of data
    autumn = vfe[(vfe.APT_ICAO == APT) & vfe.MONTH_NUM.isin([10, 11]) & recent]
    lv7 = autumn.TOT_TIME_LEVEL_SECONDS_DESCENT_BELOW_7000 / autumn.NBR_FLIGHTS_DESCENT
    print(f"  autumn months below 7,000 ft: {lv7.min():.0f} to {lv7.max():.0f} s per arrival "
          f"({len(autumn)} months, to compare with MAINTAIN)")

    fig6_ranking(big, a.year, a.min_arrivals)
    r = fig7_monthly(vfe)
    print(f"Correlation monthly arrivals vs level time (excl. Covid): {r:.2f}")


if __name__ == "__main__":
    main()
