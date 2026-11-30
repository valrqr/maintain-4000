"""Chapter 2.1: what Point Merge did to continuous descent at Lisbon.

Lisbon (LPPT) switched its arrivals to a Point Merge system on 16 May 2024.
Porto (LPPR) and Faro (LPFR), same country and same air navigation provider,
changed nothing comparable and serve as a comparison.

Uses the EUROCONTROL files read by 06_europe.py (data/eurocontrol/) and draws:

    docs/img/fig8_lisbonne_palier.png    level time per arrival, month by month
    docs/img/fig9_lisbonne_altitude.png  altitude where continuous descent starts

Usage:
    python scripts/07_point_merge.py
"""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
europe = importlib.import_module("06_europe")      # reads the EUROCONTROL files
figs = europe.figs                                  # same colours and helpers
plt = figs.plt

TARGET = "LPPT"
COMPARISON = {"LPPR": "Porto", "LPFR": "Faro"}
SWITCH = pd.Timestamp("2024-05-16")                 # Point Merge go-live at Lisbon
SEASON = range(6, 11)                               # June to October
BEFORE, AFTER = 2023, 2025                          # two full seasons, one each side


def monthly(vfe: pd.DataFrame, apt: str) -> pd.DataFrame:
    """One row per month for one airport, from 2022."""
    d = vfe[(vfe.APT_ICAO == apt) & (vfe.YEAR >= 2022)].copy()
    d["date"] = pd.to_datetime(dict(year=d.YEAR, month=d.MONTH_NUM, day=1))
    d["level_per_arr"] = d.TOT_TIME_LEVEL_SECONDS_DESCENT / d.NBR_FLIGHTS_DESCENT
    return d.sort_values("date")


def season(vfe: pd.DataFrame, apt: str, year: int) -> dict:
    """June to October totals for one airport and one year, per arrival."""
    d = vfe[(vfe.APT_ICAO == apt) & (vfe.YEAR == year) & vfe.MONTH_NUM.isin(SEASON)]
    arr = d.NBR_FLIGHTS_DESCENT.sum()
    return {
        "arrivals": int(arr),
        "level_s": d.TOT_TIME_LEVEL_SECONDS_DESCENT.sum() / arr,
        "level7_s": d.TOT_TIME_LEVEL_SECONDS_DESCENT_BELOW_7000.sum() / arr,
        "cdo_pct": 100 * d.NBR_CDO_FLIGHTS.sum() / arr,
        "co2_kg": d.TOT_DELTA_CO2_KG_DESCENT.sum() / arr,
    }


def switch_line(ax, label: bool = True) -> None:
    ax.axvline(SWITCH, color=figs.INK_2, lw=1, ls="--", zorder=1)
    if label:
        ax.annotate("Point Merge\n16 mai 2024", (SWITCH, 1), xycoords=("data", "axes fraction"),
                    xytext=(-6, -4), textcoords="offset points", va="top", ha="right", fontsize=9.5,
                    color=figs.INK_2)


# --------------------------------------------------------------------------- #
def fig8_level_time(vfe: pd.DataFrame) -> tuple[float, float]:
    """Level time per arrival at Lisbon, Porto and Faro, month by month."""
    fig, ax = plt.subplots(figsize=(9, 5.2))
    for apt, name in COMPARISON.items():
        d = monthly(vfe, apt)
        ax.plot(d.date, d.level_per_arr, color=figs.NEUTRAL, lw=1.6, zorder=2)
        ax.annotate(name, (d.date.iloc[-1], d.level_per_arr.iloc[-1]), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=10, color=figs.INK_2)
    d = monthly(vfe, TARGET)
    ax.plot(d.date, d.level_per_arr, color=figs.ACCENT, lw=2.4, zorder=3)
    ax.annotate("Lisbonne", (d.date.iloc[-1], d.level_per_arr.iloc[-1]), xytext=(6, 0),
                textcoords="offset points", va="center", fontsize=10.5, fontweight="bold",
                color=figs.INK)
    switch_line(ax)
    ax.set_ylim(bottom=0)
    ax.set_ylabel("Temps en palier en descente, par arrivée (s)")
    ax.grid(axis="x", visible=False)

    before = season(vfe, TARGET, BEFORE)["level_s"]
    after = season(vfe, TARGET, AFTER)["level_s"]
    figs.titles(ax, f"À Lisbonne, le temps en palier a été multiplié par {figs.fr(after / before, 1)} "
                    f"avec le Point Merge",
                f"Juin-octobre : {figs.fr(before)} s par arrivée en {BEFORE}, {figs.fr(after)} s en {AFTER}. "
                f"Porto et Faro (même pays) restent stables. Source : EUROCONTROL")
    figs.save(fig, "fig8_lisbonne_palier.png")
    return before, after


def fig9_cdo_altitude(vfe: pd.DataFrame) -> tuple[float, float]:
    """Median altitude below which descents are continuous, at Lisbon."""
    d = monthly(vfe, TARGET)
    before = d.loc[(d.date >= "2022-06-01") & (d.date < "2024-05-01"), "MEDIAN_CDO_ALT"].median()
    after = d.loc[d.date >= "2024-06-01", "MEDIAN_CDO_ALT"].median()

    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.plot(d.date, d.MEDIAN_CDO_ALT, color=figs.ACCENT, lw=2.4, marker="o", ms=3.5, zorder=3)
    switch_line(ax)
    ax.set_ylim(0, 40_000)
    ax.yaxis.set_major_formatter(lambda y, _: figs.fr(y))
    ax.set_ylabel("Altitude médiane (ft)")
    ax.grid(axis="x", visible=False)
    figs.titles(ax, f"La descente continue ne commence plus que vers {figs.fr(round(after, -2))} ft",
                f"Lisbonne, altitude médiane sous laquelle la descente est continue : "
                f"{figs.fr(round(before, -2))} ft avant le Point Merge. Source : EUROCONTROL")
    figs.save(fig, "fig9_lisbonne_altitude.png")
    return before, after


# --------------------------------------------------------------------------- #
def main() -> None:
    vfe = europe.read_data_sheet("Vertical_Flight_Efficiency_cdo_cco")
    if vfe is None:
        sys.exit(f"Missing {europe.SRC}/Vertical_Flight_Efficiency_cdo_cco.xlsx (see README).")

    rows = []
    for apt in [TARGET, *COMPARISON]:
        for year in (BEFORE, AFTER):
            rows.append({"airport": apt, "season": f"Jun-Oct {year}", **season(vfe, apt, year)})
    print(pd.DataFrame(rows).round(1).to_string(index=False))

    asma = europe.read_data_sheet("ASMA_Additional_Time")
    for year in (BEFORE, AFTER):
        z = europe.additional_time(asma, year, [TARGET])
        if z is not None and len(z):
            print(f"Lisbon ASMA additional time {year}: {z.add_per_flight.iloc[0]:.2f} min per arrival")

    fig8_level_time(vfe)
    b, a = fig9_cdo_altitude(vfe)
    print(f"Lisbon median CDO altitude: {b:,.0f} ft before, {a:,.0f} ft after")


if __name__ == "__main__":
    main()
