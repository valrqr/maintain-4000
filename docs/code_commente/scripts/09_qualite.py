# =============================================================================
# 09_qualite.py : CHAPITRE 2.3, UN SYSTÈME DE GESTION DE LA SÉCURITÉ APPLIQUÉ À L'OUTIL
# -----------------------------------------------------------------------------
# On applique à l'outil lui-même les outils d'un système de gestion de la
# sécurité (SMS) : indicateurs de qualité des données avec seuils d'alerte,
# matrice de risque avant / après barrières, nœud papillon (bow-tie).
# Analogie : avant de croire le thermomètre, on vérifie qu'il est bien
# branché, chaque jour, et on note chaque fois qu'il s'est trompé.
# ⚠️ Copie annotée pour la lecture : exécute la version du dossier scripts/.
# =============================================================================
# Docstring : rôle du script, entrées, sorties, commande.
"""Chapter 2.3: a safety management system applied to the tool, the safety of a data product.

Applies safety-management tools to MAINTAIN itself:
    - data-quality safety performance indicators (SPI) with alert levels, per sampled day
      of chapter 2.2: coverage against EUROCONTROL, tracking depth on final, runway found
    - sensitivity of the go-around rate to the days in alert
    - risk matrix (before / after barriers) from docs/securite/registre_dangers.csv
    - bow-tie of the main hazard: "a wrong indicator is published"

Inputs: data/adsblol/ (built by 08_go_arounds.py), data/eurocontrol/Airport_Traffic.xlsx
(EUROCONTROL airport traffic dataset), docs/securite/*.csv.
Outputs: docs/img/fig12_spi_qualite.png, fig13_matrice_risque.png, fig14_bowtie.png,
data/processed/spi_qualite.csv.

Usage:
    python scripts/09_qualite.py
"""
# Permet d'écrire « X | None » dans les annotations de type.
from __future__ import annotations

# importlib : importe des scripts dont le nom commence par un chiffre.
import importlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Racine du repo, dossier des documents de sécurité, dossier des résultats.
ROOT = Path(__file__).resolve().parents[1]
SECU = ROOT / "docs" / "securite"
PROCESSED = ROOT / "data" / "processed"
sys.path.insert(0, str(ROOT / "scripts"))

# On réutilise la détection du chapitre 2.2 (08), la lecture des fichiers
# EUROCONTROL du chapitre 2 (06) et le style des figures (04).
ga = importlib.import_module("08_go_arounds")
europe = importlib.import_module("06_europe")
figs = importlib.import_module("04_figures")
plt = figs.plt

# Alert levels of the data-quality SPIs (a day in alert is flagged, not deleted)
# Seuils d'alerte des indicateurs (SPI). Un jour en alerte est signalé et
# examiné, pas supprimé d'office.
ALERT_COVERAGE = 90.0      # % of EUROCONTROL IFR arrivals found in the ADS-B data
ALERT_DEPTH = 90.0         # % of arrivals tracked down to 300 ft or lower on final
ALERT_RUNWAY = 5.0         # % of arrivals whose runway could not be found
# « Suivi jusqu'en courte finale » = l'avion est vu à 300 ft ou plus bas.
DEPTH_FT = 300

# Risk matrix inspired by the ICAO Safety Management Manual (Doc 9859):
# likelihood 5 (frequent) to 1 (extremely improbable), severity A (catastrophic) to E.
# Matrice de risque inspirée du manuel SMS de l'OACI : probabilité de 5
# (fréquent) à 1 (extrêmement improbable), gravité de A (catastrophique) à E.
# Chaque case est intolérable, tolérable ou acceptable.
INTOLERABLE = {"5A", "5B", "5C", "4A", "4B", "3A"}
ACCEPTABLE = {"3E", "2D", "2E", "1B", "1C", "1D", "1E"}
# Couleurs de fond des trois zones et libellés des axes.
TOLERANCE_COLORS = {"intolérable": "#f2c4bc", "tolérable": "#f5e3b8", "acceptable": "#d6e9cf"}
LIKELIHOOD = {5: "5 fréquent", 4: "4 occasionnel", 3: "3 éloigné",
              2: "2 improbable", 1: "1 extrêmement\nimprobable"}
SEVERITY = {"A": "A\ncatastrophique", "B": "B\ndangereux", "C": "C\nmajeur",
            "D": "D\nmineur", "E": "E\nnégligeable"}


# --------------------------------------------------------------------------- #
# 1. Data-quality SPIs
# --------------------------------------------------------------------------- #
# Compte les arrivées vues jusqu'à 300 ft dans les 3 NM, avec la même
# définition d'« arrivée » que le chapitre 2.2.
def depth_count(path: Path) -> int:
    """Arrivals tracked down to DEPTH_FT or lower within 3 NM (same arrival rule as 08)."""
    df = pd.read_parquet(path).sort_values(["icao", "t"])
    df["d_nm"] = ga.dist_nm(df.lat, df.lon)
    # Un trou de plus de 20 min dans la trace = un autre vol.
    df["flight"] = (df.groupby("icao").t.diff() > ga.GAP_S).cumsum()
    n = 0
    for _, x in df.groupby(["icao", "flight"]):
        xa = x[~x.ground].reset_index(drop=True)
        low = xa[(xa.d_nm < 6) & (xa.alt < 1500)]
        if low.empty:
            continue
        k0 = low.index[0]
        # Pas une arrivée (départ, hélicoptère) : on passe.
        if k0 == 0 or xa.alt[:k0].max() < 3000:
            continue
        # Point le plus bas vu dans les 3 derniers NM.
        final = xa[xa.d_nm < 3]
        n += int(len(final) > 0 and final.alt.min() <= DEPTH_FT)
    return n


# Calcule les indicateurs pour chacun des 30 jours de l'échantillon.
def daily_spis() -> pd.DataFrame:
    # Trafic IFR quotidien d'EUROCONTROL : la référence du nombre réel d'arrivées.
    traffic = europe.read_data_sheet("Airport_Traffic")
    if traffic is None:
        sys.exit("data/eurocontrol/Airport_Traffic.xlsx is missing (EUROCONTROL airport traffic).")
    # Arrivées IFR à Nice, indexées par jour au format AAAAMMJJ.
    ifr = (traffic[traffic.APT_ICAO == "LFMN"]
           .assign(day=lambda d: pd.to_datetime(d.FLT_DATE).dt.strftime("%Y%m%d"))
           .set_index("day").FLT_ARR_IFR_2)
    rows = []
    for path in sorted(ga.DAYS_DIR.glob("nice_*.parquet")):
        # Arrivées et remises de gaz détectées ce jour-là (chapitre 2.2).
        arrivals, gas = ga.detect_day(path)
        a = pd.DataFrame(arrivals)
        day = path.stem[-8:]
        rows.append(dict(day=day, arrivals=len(a), ifr_eurocontrol=int(ifr[day]),
                         tracked_low=depth_count(path), runway_unknown=int((a.runway == "?").sum()),
                         go_arounds=len(gas)))
    s = pd.DataFrame(rows)
    # SPI-1 : part des arrivées réelles captées par la source.
    s["spi1_coverage"] = 100 * s.arrivals / s.ifr_eurocontrol
    # SPI-2 : part des arrivées suivies jusqu'en courte finale.
    s["spi2_depth"] = 100 * s.tracked_low / s.arrivals
    # SPI-3 : part des arrivées dont la piste n'a pas pu être trouvée.
    s["spi3_runway_unknown"] = 100 * s.runway_unknown / s.arrivals
    # Un jour est en alerte si au moins un indicateur franchit son seuil.
    s["alert"] = ((s.spi1_coverage < ALERT_COVERAGE) | (s.spi2_depth < ALERT_DEPTH)
                  | (s.spi3_runway_unknown > ALERT_RUNWAY))
    return s


# Figure 12 : les indicateurs jour par jour, avec la zone sous le seuil en gris
# et la date des jours en alerte.
def fig12_spi(s: pd.DataFrame) -> None:
    dates = pd.to_datetime(s.day)
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.axhspan(0, ALERT_COVERAGE, color=figs.GRID, alpha=0.6, lw=0)
    ax.axhline(ALERT_COVERAGE, color=figs.INK_2, lw=1, ls=(0, (4, 3)))
    ax.text(dates.max(), ALERT_COVERAGE - 2, f"seuil d'alerte : {ALERT_COVERAGE:.0f} %",
            fontsize=9, color=figs.INK_2, va="top", ha="right")
    ax.plot(dates, s.spi1_coverage.clip(upper=110), "o-", color=figs.ACCENT, lw=1.8, ms=5,
            label="SPI-1 : arrivées captées / arrivées IFR EUROCONTROL")
    ax.plot(dates, s.spi2_depth, "s--", color=figs.INK_2, lw=1.2, ms=4,
            label=f"SPI-2 : arrivées suivies jusqu'à {DEPTH_FT} ft en finale")
    # Étiquette de date sous chaque jour en alerte.
    for _, r in s[s.alert].iterrows():
        low = min(r.spi1_coverage, r.spi2_depth)
        ax.annotate(pd.to_datetime(r.day).strftime("%d/%m"), (pd.to_datetime(r.day), low),
                    xytext=(0, -16), textcoords="offset points", ha="center",
                    fontsize=9, color=figs.INK)
    ax.set_ylim(0, 112)
    ax.set_ylabel("%")
    ax.legend(loc="lower right", bbox_to_anchor=(1, 0.08), frameon=False, fontsize=9)
    n_alert = int(s.alert.sum())
    figs.titles(ax, f"{n_alert} jours sur {len(s)} sous le seuil de qualité",
                "Indicateurs de qualité des données ADSB.lol à Nice, par jour de l'échantillon 2025")
    figs.save(fig, "fig12_spi_qualite.png")


# --------------------------------------------------------------------------- #
# 2. Risk matrix and bow-tie
# --------------------------------------------------------------------------- #
# Zone de la matrice (intolérable, tolérable, acceptable) pour une case.
def tolerance(likelihood: int, severity: str) -> str:
    cell = f"{likelihood}{severity}"
    if cell in INTOLERABLE:
        return "intolérable"
    return "acceptable" if cell in ACCEPTABLE else "tolérable"


# Figure 13 : deux matrices côte à côte, avant et après les barrières ; chaque
# danger du registre (H1 à H11) est écrit dans sa case.
def fig13_matrix(reg: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.6), sharey=True)
    for ax, (p_col, g_col, label) in zip(axes, [("prob_init", "grav_init", "avant les barrières"),
                                                 ("prob_res", "grav_res", "après les barrières")]):
        for i, sev in enumerate("ABCDE"):
            for lik in range(1, 6):
                ax.add_patch(plt.Rectangle((i, lik - 1), 1, 1, lw=1.5, ec=figs.SURFACE,
                                           fc=TOLERANCE_COLORS[tolerance(lik, sev)]))
                # Dangers qui tombent dans cette case (deux par ligne).
                ids = reg[(reg[p_col] == lik) & (reg[g_col] == sev)].id.tolist()
                if ids:
                    ax.text(i + 0.5, lik - 0.5, "\n".join(", ".join(ids[k:k + 2])
                                                        for k in range(0, len(ids), 2)),
                            ha="center", va="center", fontsize=10, color=figs.INK,
                            fontweight="bold")
        ax.set_xlim(0, 5)
        ax.set_ylim(0, 5)
        ax.set_xticks(np.arange(5) + 0.5, [SEVERITY[s] for s in "ABCDE"], fontsize=8.5)
        ax.set_yticks(np.arange(5) + 0.5, [LIKELIHOOD[k] for k in range(1, 6)], fontsize=8.5)
        ax.tick_params(length=0)
        ax.grid(False)
        for side in ax.spines.values():
            side.set_visible(False)
        ax.set_title(label, fontsize=11, color=figs.INK, loc="left")
    # Légende des trois zones, sous les matrices.
    handles = [plt.Rectangle((0, 0), 1, 1, fc=c) for c in TOLERANCE_COLORS.values()]
    fig.legend(handles, list(TOLERANCE_COLORS), loc="lower center", ncol=3, frameon=False,
               fontsize=9.5, bbox_to_anchor=(0.5, -0.01))
    fig.suptitle("Onze dangers, tous ramenés hors de la zone intolérable", x=0.06, ha="left",
                 fontsize=15, fontweight="bold", color=figs.INK, y=1.0)
    fig.text(0.06, 0.915, "Registre des dangers de MAINTAIN : probabilité × gravité, matrice "
             "inspirée du manuel SMS de l'OACI (Doc 9859)", fontsize=10.5, color=figs.INK_2)
    fig.subplots_adjust(left=0.12, right=0.98, top=0.86, bottom=0.17, wspace=0.08)
    figs.save(fig, "fig13_matrice_risque.png")


# Contenu du nœud papillon : menaces, barrières de prévention, barrières de
# récupération, conséquences.
BOWTIE_THREATS = ["H1  source qui ne voit pas tout", "H2  archive incomplète",
                  "H3  faux positifs", "H5  mauvaise piste", "H9  chiffre recopié à la main"]
BOWTIE_PREVENT = ["SPI-1 et SPI-2 par jour", "contrôle des volumes", "filtres + revue de 100 %",
                  "règle de cap + SPI-3", "chiffres sortis du script"]
BOWTIE_RECOVER = ["limites publiées", "journal des événements", "erratum dans le README",
                  "vols désidentifiés"]
BOWTIE_CONSEQ = ["décision de sécurité infondée", "mise en cause injuste\n(aéroport, équipage)",
                 "perte de confiance dans l'outil", "temps perdu à corriger"]


# Dessine une boîte avec son texte centré.
def _box(ax, x, y, text, fc, ec, w, h=0.62, size=9, weight="normal"):
    ax.add_patch(plt.Rectangle((x - w / 2, y - h / 2), w, h, fc=fc, ec=ec, lw=1.2))
    ax.text(x, y, text, ha="center", va="center", fontsize=size, color=figs.INK,
            fontweight=weight)


# Figure 14 : le nœud papillon. Au centre l'événement redouté ; à gauche ce qui
# peut le causer, à droite ce qu'il peut entraîner ; les barrières en bleu.
def fig14_bowtie() -> None:
    fig, ax = plt.subplots(figsize=(13, 6.2))
    ax.set_xlim(0, 15)
    ax.set_ylim(-0.2, 5.4)
    ax.axis("off")
    # Position et largeur de chaque colonne.
    cx, cy, cw = 7.5, 2.5, 2.4                       # central event
    x_thr, x_pre, x_rec, x_con = 1.6, 4.8, 10.2, 13.4
    w_side, w_bar = 3.0, 2.6
    blue = "#e8f0fb"
    # Côté gauche : menace → barrière de prévention → événement central.
    for i, (threat, barrier) in enumerate(zip(BOWTIE_THREATS, BOWTIE_PREVENT)):
        y = 4.6 - i * 1.05
        ax.plot([x_thr, x_pre], [y, y], color=figs.NEUTRAL, lw=1.2, zorder=0)
        ax.plot([x_pre + w_bar / 2, cx - cw / 2], [y, cy], color=figs.NEUTRAL, lw=1.2, zorder=0)
        _box(ax, x_thr, y, threat, figs.SURFACE, figs.INK_2, w_side)
        _box(ax, x_pre, y, barrier, blue, figs.ACCENT, w_bar, h=0.52, size=8.5)
    # Côté droit : événement central → barrière de récupération → conséquence.
    for i, (rec, cons) in enumerate(zip(BOWTIE_RECOVER, BOWTIE_CONSEQ)):
        y = 4.1 - i * 1.2
        ax.plot([cx + cw / 2, x_rec - w_bar / 2], [cy, y], color=figs.NEUTRAL, lw=1.2, zorder=0)
        ax.plot([x_rec, x_con], [y, y], color=figs.NEUTRAL, lw=1.2, zorder=0)
        _box(ax, x_rec, y, rec, blue, figs.ACCENT, w_bar, h=0.52, size=8.5)
        _box(ax, x_con, y, cons, figs.SURFACE, figs.INK_2, w_side, h=0.72)
    _box(ax, cx, cy, "Un indicateur\nerroné est publié", "#f2c4bc", figs.INK, cw, h=1.2,
         size=11, weight="bold")
    for x, label, color in [(x_thr, "MENACES", figs.INK_2), (x_pre, "PRÉVENTION", figs.ACCENT),
                            (x_rec, "RÉCUPÉRATION", figs.ACCENT), (x_con, "CONSÉQUENCES", figs.INK_2)]:
        ax.text(x, 5.25, label, ha="center", fontsize=9, color=color, fontweight="bold")
    figs.titles(ax, "Le danger principal d'un produit data : publier un indicateur faux",
                "Nœud papillon (bow-tie) de MAINTAIN : causes à gauche, conséquences à droite, "
                "barrières en bleu")
    figs.save(fig, "fig14_bowtie.png")


# --------------------------------------------------------------------------- #
# Enchaîne le calcul des indicateurs et les figures, et affiche les chiffres du README.
def main() -> None:
    print("1. Data-quality SPIs")
    s = daily_spis()
    PROCESSED.mkdir(parents=True, exist_ok=True)
    s.to_csv(PROCESSED / "spi_qualite.csv", index=False)
    # Totaux sur les 30 jours, puis valeur la plus défavorable de chaque indicateur.
    tot = s[["arrivals", "ifr_eurocontrol", "tracked_low", "runway_unknown"]].sum()
    print(f"  SPI-1 coverage {100 * tot.arrivals / tot.ifr_eurocontrol:.1f} % "
          f"(lowest day {s.spi1_coverage.min():.0f} %)")
    print(f"  SPI-2 depth {100 * tot.tracked_low / tot.arrivals:.1f} % "
          f"(lowest day {s.spi2_depth.min():.0f} %)")
    print(f"  SPI-3 runway unknown {100 * tot.runway_unknown / tot.arrivals:.1f} % "
          f"(highest day {s.spi3_runway_unknown.max():.0f} %)")
    print("  days in alert:", ", ".join(s[s.alert].day))
    # SPI-4 : part des candidats écartés lors de la revue visuelle des remises de gaz.
    review = pd.read_csv(SECU / "revue_remises_de_gaz.csv")
    rejected = (review.verdict == "écarté").sum()
    print(f"  SPI-4 candidates rejected at review: {rejected}/{len(review)} "
          f"({100 * rejected / len(review):.0f} %)")

    # Test de sensibilité : le taux de remises de gaz change-t-il sans les jours
    # en alerte ? Si non, la conclusion tient et les jours sont gardés.
    ok = s[~s.alert]
    r_all = ga.rate_per_1000(int(s.go_arounds.sum()), int(s.arrivals.sum()))
    r_ok = ga.rate_per_1000(int(ok.go_arounds.sum()), int(ok.arrivals.sum()))
    print(f"  go-around rate, all days {r_all[0]:.1f} ({r_all[1]:.1f}-{r_all[2]:.1f}); "
          f"without days in alert {r_ok[0]:.1f} ({r_ok[1]:.1f}-{r_ok[2]:.1f})")

    print("2. Figures")
    # Registre des dangers, et zone de chaque danger avant et après barrières.
    reg = pd.read_csv(SECU / "registre_dangers.csv")
    for col in ("init", "res"):
        reg[f"tol_{col}"] = [tolerance(p, g) for p, g in zip(reg[f"prob_{col}"], reg[f"grav_{col}"])]
    print(reg[["id", "tol_init", "tol_res"]].to_string(index=False))
    fig12_spi(s)
    fig13_matrix(reg)
    fig14_bowtie()


# Point d'entrée : « python scripts/09_qualite.py ».
if __name__ == "__main__":
    main()
