# =============================================================================
# 07_benchmark.py : QUI FAIT MIEUX QUE NICE, ET COMMENT ?
# -----------------------------------------------------------------------------
# Deux comparaisons :
#   1. Les aéroports français, avec les chiffres publiés par la DGAC : même
#      prestataire de navigation (DSNA), mêmes règles, et pourtant Nice recule
#      quand les autres progressent.
#   2. Trois aéroports équipés d'un Point Merge (Oslo, Dublin, Lisbonne) : le
#      même outil donne des résultats très différents selon sa mise en œuvre.
# Analogie : avant de changer de recette, on regarde ce que font les cuisines
# voisines avec les mêmes ingrédients.
# ⚠️ Copie annotée pour la lecture : exécute la version du dossier scripts/.
# =============================================================================

# Docstring : rôle du script, figures produites, commande.
"""Chapter 2.1: who does better than Nice, and how.

Two figures:

    docs/img/fig8_dgac_cdo.png        continuous descents from FL75 at French airports,
                                      2019 vs 2025 (DGAC figures, typed in below)
    docs/img/fig9_point_merge.png     share of continuous descents at three Point Merge
                                      airports (Oslo, Dublin, Lisbon) and at Nice,
                                      from the EUROCONTROL file read by 06_europe.py

Also prints the Lisbon before/after table (June to October 2023 vs 2025).

Usage:
    python scripts/07_benchmark.py
"""
# Permet d'écrire « pd.Series » et « int » dans les annotations de type sans souci.
from __future__ import annotations

# importlib : importe 06_europe.py, dont le nom commence par un chiffre.
import importlib
import sys
from pathlib import Path

import pandas as pd

# Racine du repo = dossier parent de scripts/.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
# On réutilise la lecture des fichiers EUROCONTROL du chapitre 2 (avec cache Parquet).
europe = importlib.import_module("06_europe")      # reads the EUROCONTROL files
# ... et les couleurs et fonctions communes à toutes les figures.
figs = europe.figs                                  # same colours and helpers
plt = figs.plt

# DGAC, "Mise en oeuvre de procédures de descente continue sur les grands aéroports
# en France", CDO from FL75, % of arrivals (page read on 30/11/2026).
# Les chiffres de la DGAC sont publiés sur une page web, pas dans un fichier :
# on les recopie ici, avec la source et la date de lecture.
# Pour chaque aéroport : (taux 2019, taux 2025), en % des arrivées.
DGAC_CDO = {
    "Marseille-Provence": (55.4, 56.8),
    "Lyon-Saint-Exupéry": (44.6, 56.8),
    "Toulouse-Blagnac": (46.2, 56.4),
    "Bâle-Mulhouse": (49.0, 55.7),
    "Nantes-Atlantique": (42.2, 54.7),
    "Bordeaux-Mérignac": (49.5, 59.2),
    "Beauvais-Tillé": (34.7, 37.2),
    "Nice-Côte d'Azur": (30.9, 27.8),
    "Paris-Orly": (30.1, 40.4),
    "Paris-Charles de Gaulle": (21.2, 20.0),
}
# Le nom exact de Nice dans ce dictionnaire, pour la mettre en avant.
NICE = "Nice-Côte d'Azur"

# Les trois aéroports à Point Merge : code OACI → (nom affiché, date de mise en service).
POINT_MERGE = {"ENGM": ("Oslo", "depuis 2011"), "EIDW": ("Dublin", "depuis 2012"),
               "LPPT": ("Lisbonne", "depuis mai 2024")}
# Code OACI de Nice dans les fichiers EUROCONTROL.
APT = "LFMN"
# Juin à octobre : on compare toujours la même saison, le trafic variant beaucoup.
SEASON = range(6, 11)                               # June to October


# --------------------------------------------------------------------------- #
# Figure 8 : une ligne par aéroport, une flèche de 2019 vers 2025.
# Une flèche vers la droite = progrès ; vers la gauche = recul. Nice en bleu.
def fig8_dgac() -> int:
    """2019 -> 2025 for each French airport, one row each, sorted by 2025."""
    # Tri par taux 2025 : le meilleur en haut (barh/plot dessinent de bas en haut).
    rows = sorted(DGAC_CDO.items(), key=lambda kv: kv[1][1])
    fig, ax = plt.subplots(figsize=(9, 5.6))
    for y, (name, (v19, v25)) in enumerate(rows):
        main = name == NICE
        color = figs.ACCENT if main else figs.NEUTRAL
        # Une flèche sans texte, de la valeur 2019 (xytext) à la valeur 2025 (xy).
        ax.annotate("", xy=(v25, y), xytext=(v19, y),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=2.4 if main else 1.6,
                                    shrinkA=4, shrinkB=2, mutation_scale=12))
        # Un rond creux marque le point de départ (2019).
        ax.plot(v19, y, "o", ms=6, color=figs.SURFACE, markeredgecolor=color, markeredgewidth=1.6)
        # Les deux valeurs écrites à droite de la flèche, quel que soit son sens.
        ax.text(max(v19, v25) + 1.5, y, f"{figs.fr(v19, 1)} → {figs.fr(v25, 1)} %", va="center",
                fontsize=9.5, color=figs.INK if main else figs.INK_2,
                fontweight="bold" if main else "normal")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([n for n, _ in rows])
    # Le nom de Nice en gras sur l'axe.
    for label in ax.get_yticklabels():
        if label.get_text() == NICE:
            label.set_fontweight("bold")
    ax.set_xlim(10, 75)
    ax.set_xlabel("Arrivées en descente continue depuis le FL75 (%)")
    ax.grid(axis="y", visible=False)
    # Le titre n'affirme « seul aéroport de province » que si les données le confirment :
    # liste des aéroports de province (hors Paris) dont le taux a baissé.
    down = [n for n, (a, b) in DGAC_CDO.items() if b < a and not n.startswith("Paris")]
    provinces = [n for n in DGAC_CDO if not n.startswith("Paris")]
    title = (f"Nice, seul aéroport de province où la descente continue recule"
             if down == [NICE] else "Descente continue dans les aéroports français")
    figs.titles(ax, title,
                f"Évolution 2019 → 2025 sur {len(provinces)} aéroports de province et 2 parisiens. "
                f"Source : DGAC")
    figs.save(fig, "fig8_dgac_cdo.png")
    return len(provinces)


# Part annuelle des arrivées en descente continue pour un aéroport (fichier EUROCONTROL).
# Attention : la définition d'EUROCONTROL (toute la descente, dans un rayon de 200 NM)
# n'est pas celle de la DGAC (à partir du FL75) : les chiffres ne se comparent pas entre eux.
def yearly_cdo(vfe: pd.DataFrame, apt: str) -> pd.Series:
    d = vfe[(vfe.APT_ICAO == apt) & (vfe.YEAR >= 2015)]
    g = d.groupby("YEAR")[["NBR_CDO_FLIGHTS", "NBR_FLIGHTS_DESCENT"]].sum()
    return 100 * g.NBR_CDO_FLIGHTS / g.NBR_FLIGHTS_DESCENT


# Figure 9 : une courbe par aéroport à Point Merge, plus Nice en bleu.
def fig9_point_merge(vfe: pd.DataFrame) -> None:
    """Share of continuous descents by year: three Point Merge airports and Nice."""
    last = int(vfe.YEAR.max())
    fig, ax = plt.subplots(figsize=(9, 5.2))
    for apt, (name, since) in POINT_MERGE.items():
        s = yearly_cdo(vfe, apt)
        # Lisbonne, où se produit la rupture, en gris plus foncé que Oslo et Dublin.
        color = figs.INK_2 if apt == "LPPT" else figs.NEUTRAL   # Lisbon, the break, a shade darker
        ax.plot(s.index, s.values, color=color, lw=1.8, marker="o", ms=3.5, zorder=2)
        ax.annotate(f"{name} ({since})", (s.index[-1], s.iloc[-1]), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=10, color=figs.INK_2)
    s = yearly_cdo(vfe, APT)
    ax.plot(s.index, s.values, color=figs.ACCENT, lw=2.4, marker="o", ms=4, zorder=3)
    ax.annotate("Nice", (s.index[-1], s.iloc[-1]), xytext=(6, 0),
                textcoords="offset points", va="center", fontsize=10.5, fontweight="bold",
                color=figs.INK)
    ax.set_ylim(0, 80)
    # La dernière année est incomplète (janvier à octobre) : c'est précisé dans le sous-titre.
    ax.set_xlim(2015, last + 0.2)
    ax.set_ylabel("Arrivées en descente continue (%)")
    ax.grid(axis="x", visible=False)
    figs.titles(ax, "Le même outil, des résultats opposés",
                f"Part des arrivées en descente continue, par an ({last} : janvier à octobre). "
                f"Source : EUROCONTROL")
    figs.save(fig, "fig9_point_merge.png")


# Le tableau avant/après de Lisbonne, avec Porto et Faro comme témoins (même pays).
def lisbon_table(vfe: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for apt in ["LPPT", "LPPR", "LPFR"]:
        for year in (2023, 2025):
            d = vfe[(vfe.APT_ICAO == apt) & (vfe.YEAR == year) & vfe.MONTH_NUM.isin(SEASON)]
            arr = d.NBR_FLIGHTS_DESCENT.sum()
            rows.append({"airport": apt, "season": f"Jun-Oct {year}", "arrivals": int(arr),
                         "level_s": d.TOT_TIME_LEVEL_SECONDS_DESCENT.sum() / arr,
                         "level7_s": d.TOT_TIME_LEVEL_SECONDS_DESCENT_BELOW_7000.sum() / arr,
                         "cdo_pct": 100 * d.NBR_CDO_FLIGHTS.sum() / arr})
    return pd.DataFrame(rows).round(1)


# --------------------------------------------------------------------------- #
# Programme principal : figure DGAC (sans fichier), puis figure et tableaux EUROCONTROL.
def main() -> None:
    fig8_dgac()
    vfe = europe.read_data_sheet("Vertical_Flight_Efficiency_cdo_cco")
    if vfe is None:
        sys.exit(f"Missing {europe.SRC}/Vertical_Flight_Efficiency_cdo_cco.xlsx (see README).")
    fig9_point_merge(vfe)
    print(lisbon_table(vfe).to_string(index=False))
    # Orly, Luton et Nice : palier sous 7 000 ft et palier total, 2019 contre 2025.
    # Luton montre qu'un progrès sous 7 000 ft peut s'accompagner d'un total inchangé.
    for apt in ["LFPO", "EGGW", APT]:
        d = vfe[(vfe.APT_ICAO == apt) & vfe.YEAR.isin([2019, 2025])]
        g = d.groupby("YEAR")[["TOT_TIME_LEVEL_SECONDS_DESCENT_BELOW_7000",
                               "TOT_TIME_LEVEL_SECONDS_DESCENT", "NBR_FLIGHTS_DESCENT"]].sum()
        lv7 = g.iloc[:, 0] / g.NBR_FLIGHTS_DESCENT
        lv = g.iloc[:, 1] / g.NBR_FLIGHTS_DESCENT
        print(f"{apt}: below 7,000 ft {lv7.loc[2019]:.0f} -> {lv7.loc[2025]:.0f} s, "
              f"total {lv.loc[2019]:.0f} -> {lv.loc[2025]:.0f} s per arrival (2019 -> 2025)")


if __name__ == "__main__":
    main()
