# =============================================================================
# 07_point_merge.py : CE QUE LE POINT MERGE A FAIT À LA DESCENTE CONTINUE (LISBONNE)
# -----------------------------------------------------------------------------
# Le Point Merge est une méthode de mise en file des arrivées : au lieu de guider
# chaque avion au cap, le contrôle les fait voler sur des arcs, puis les envoie
# vers un point commun quand leur tour vient. Lisbonne l'a mis en service le
# 16 mai 2024. Ce script compare Lisbonne avant et après, et la compare à Porto et
# Faro (même pays, même prestataire de navigation, sans changement comparable).
# Analogie : une « expérience naturelle ». On ne peut pas rejouer 2024 sans Point
# Merge, alors on regarde des voisins qui n'ont rien changé : si eux restent
# stables et que Lisbonne décroche, le changement vient de Lisbonne.
# ⚠️ Copie annotée pour la lecture : exécute la version du dossier scripts/.
# =============================================================================

# Docstring : rôle du script, figures produites, commande.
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
# Permet d'écrire « tuple[float, float] » dans les annotations de type.
from __future__ import annotations

# importlib : importe 06_europe.py, dont le nom commence par un chiffre.
import importlib
import sys
from pathlib import Path

import pandas as pd

# Racine du repo = dossier parent de scripts/.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
# On réutilise la lecture des fichiers EUROCONTROL (avec cache Parquet) du chapitre 2.
europe = importlib.import_module("06_europe")      # reads the EUROCONTROL files
# ... et, à travers lui, les couleurs et fonctions des autres figures (04_figures.py).
figs = europe.figs                                  # same colours and helpers
plt = figs.plt

# Lisbonne (code OACI LPPT), l'aéroport étudié.
TARGET = "LPPT"
# Les aéroports témoins, avec leur nom affiché sur le graphique.
COMPARISON = {"LPPR": "Porto", "LPFR": "Faro"}
# Date de mise en service du Point Merge, tracée en pointillés.
SWITCH = pd.Timestamp("2024-05-16")                 # Point Merge go-live at Lisbon
# On compare la même saison (juin à octobre) : le trafic varie beaucoup selon les mois.
SEASON = range(6, 11)                               # June to October
# Une saison complète de chaque côté. 2024 est exclue : la saison est à cheval.
BEFORE, AFTER = 2023, 2025                          # two full seasons, one each side


# Une ligne par mois pour un aéroport, avec le temps en palier ramené à une arrivée.
def monthly(vfe: pd.DataFrame, apt: str) -> pd.DataFrame:
    """One row per month for one airport, from 2022."""
    d = vfe[(vfe.APT_ICAO == apt) & (vfe.YEAR >= 2022)].copy()
    # Construit une vraie date (le 1er du mois) à partir de l'année et du numéro du mois.
    d["date"] = pd.to_datetime(dict(year=d.YEAR, month=d.MONTH_NUM, day=1))
    d["level_per_arr"] = d.TOT_TIME_LEVEL_SECONDS_DESCENT / d.NBR_FLIGHTS_DESCENT
    return d.sort_values("date")


# Les totaux de juin à octobre pour un aéroport et une année, ramenés à une arrivée.
# Additionner puis diviser donne une moyenne pondérée par le nombre d'arrivées.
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


# La ligne verticale « Point Merge », avec son étiquette à gauche de la ligne.
def switch_line(ax, label: bool = True) -> None:
    ax.axvline(SWITCH, color=figs.INK_2, lw=1, ls="--", zorder=1)
    if label:
        # (SWITCH, 1) : la date en x, et le haut du graphique en y (xycoords mélangés).
        ax.annotate("Point Merge\n16 mai 2024", (SWITCH, 1), xycoords=("data", "axes fraction"),
                    xytext=(-6, -4), textcoords="offset points", va="top", ha="right", fontsize=9.5,
                    color=figs.INK_2)


# --------------------------------------------------------------------------- #
# Figure 8 : le temps en palier par arrivée, mois par mois, Lisbonne contre ses témoins.
# Les témoins sont en gris, Lisbonne en bleu : un seul élément mis en avant.
def fig8_level_time(vfe: pd.DataFrame) -> tuple[float, float]:
    """Level time per arrival at Lisbon, Porto and Faro, month by month."""
    fig, ax = plt.subplots(figsize=(9, 5.2))
    # Les témoins d'abord (dessous), chacun nommé au bout de sa courbe.
    for apt, name in COMPARISON.items():
        d = monthly(vfe, apt)
        ax.plot(d.date, d.level_per_arr, color=figs.NEUTRAL, lw=1.6, zorder=2)
        ax.annotate(name, (d.date.iloc[-1], d.level_per_arr.iloc[-1]), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=10, color=figs.INK_2)
    # Lisbonne ensuite, par-dessus, plus épaisse.
    d = monthly(vfe, TARGET)
    ax.plot(d.date, d.level_per_arr, color=figs.ACCENT, lw=2.4, zorder=3)
    ax.annotate("Lisbonne", (d.date.iloc[-1], d.level_per_arr.iloc[-1]), xytext=(6, 0),
                textcoords="offset points", va="center", fontsize=10.5, fontweight="bold",
                color=figs.INK)
    switch_line(ax)
    ax.set_ylim(bottom=0)
    ax.set_ylabel("Temps en palier en descente, par arrivée (s)")
    ax.grid(axis="x", visible=False)

    # Le titre est calculé à partir des données : le rapport entre les deux saisons.
    before = season(vfe, TARGET, BEFORE)["level_s"]
    after = season(vfe, TARGET, AFTER)["level_s"]
    figs.titles(ax, f"À Lisbonne, le temps en palier a été multiplié par {figs.fr(after / before, 1)} "
                    f"avec le Point Merge",
                f"Juin-octobre : {figs.fr(before)} s par arrivée en {BEFORE}, {figs.fr(after)} s en {AFTER}. "
                f"Porto et Faro (même pays) restent stables. Source : EUROCONTROL")
    figs.save(fig, "fig8_lisbonne_palier.png")
    return before, after


# Figure 9 : l'altitude médiane sous laquelle les descentes sont continues.
# Avant, la descente était continue dès la croisière ; après, seulement sous les arcs.
def fig9_cdo_altitude(vfe: pd.DataFrame) -> tuple[float, float]:
    """Median altitude below which descents are continuous, at Lisbon."""
    d = monthly(vfe, TARGET)
    # Médiane des mois avant (juin 2022 à avril 2024) et après (depuis juin 2024).
    # Mai 2024 est exclu des deux côtés : le changement a eu lieu en plein mois.
    before = d.loc[(d.date >= "2022-06-01") & (d.date < "2024-05-01"), "MEDIAN_CDO_ALT"].median()
    after = d.loc[d.date >= "2024-06-01", "MEDIAN_CDO_ALT"].median()

    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.plot(d.date, d.MEDIAN_CDO_ALT, color=figs.ACCENT, lw=2.4, marker="o", ms=3.5, zorder=3)
    switch_line(ax)
    ax.set_ylim(0, 40_000)
    # Graduations au format français : 30 000 et non 30000.
    ax.yaxis.set_major_formatter(lambda y, _: figs.fr(y))
    ax.set_ylabel("Altitude médiane (ft)")
    ax.grid(axis="x", visible=False)
    figs.titles(ax, f"La descente continue ne commence plus que vers {figs.fr(round(after, -2))} ft",
                f"Lisbonne, altitude médiane sous laquelle la descente est continue : "
                f"{figs.fr(round(before, -2))} ft avant le Point Merge. Source : EUROCONTROL")
    figs.save(fig, "fig9_lisbonne_altitude.png")
    return before, after


# --------------------------------------------------------------------------- #
# Programme principal : tableau avant/après, temps additionnel en approche, figures.
def main() -> None:
    vfe = europe.read_data_sheet("Vertical_Flight_Efficiency_cdo_cco")
    if vfe is None:
        sys.exit(f"Missing {europe.SRC}/Vertical_Flight_Efficiency_cdo_cco.xlsx (see README).")

    # Une ligne par aéroport et par saison : arrivées, palier (total et sous 7 000 ft),
    # part de descentes continues, CO₂ attribué aux paliers.
    rows = []
    for apt in [TARGET, *COMPARISON]:
        for year in (BEFORE, AFTER):
            rows.append({"airport": apt, "season": f"Jun-Oct {year}", **season(vfe, apt, year)})
    print(pd.DataFrame(rows).round(1).to_string(index=False))

    # Le temps additionnel en approche (ASMA) : le Point Merge a-t-il au moins fluidifié l'approche ?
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
