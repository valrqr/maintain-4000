# =============================================================================
# 08_go_arounds.py : CHAPITRE 2.2, LES REMISES DE GAZ À NICE
# -----------------------------------------------------------------------------
# Après une approche interrompue à Nice, le contrôleur dit : « Go around,
# maintain 3000 ft ». Ce script compte ces remises de gaz et estime leur coût
# en carburant, à partir de l'historique public d'ADSB.lol.
# Quatre étapes : télécharger, détecter, estimer le carburant, dessiner.
# Analogie : on feuillette 30 journées d'un registre des vols, on garde les
# pages qui concernent Nice, puis on cherche les avions qui ont « raté leur
# marche » et ont dû remonter l'escalier avant de redescendre.
# ⚠️ Copie annotée pour la lecture : exécute la version du dossier scripts/.
# =============================================================================
# Docstring : rôle du script, étapes, fichiers produits, commandes.
"""Chapter 2.2: go-arounds at Nice, from ADSB.lol open data.

ATC phraseology after an interrupted approach at Nice: "Go around, maintain 3000 ft".
This script measures how often it happens and what it costs in fuel.

Steps:
    1. download   one ADSB.lol history file per sampled day (GitHub releases, ODbL licence),
                  read as a stream and reduced to the points near Nice
                  -> data/adsblol/nice_YYYYMMDD.parquet (not committed)
    2. detect     arrivals and go-arounds -> data/processed/arrivals_ga.csv, go_arounds.csv
    3. fuel       fuel burnt during each go-around (OpenAP, A320 assumption)
    4. figures    docs/img/fig10_remise_de_gaz.png    one real go-around, altitude profile
                  docs/img/fig11_taux_par_piste.png   go-around rate by runway, 95 % interval

Sample: 30 days of 2025, one every 12 days from 6 January (a day without a published
file is replaced by a close one). About 3.5 GB is downloaded per day; only a few MB are kept.

Usage:
    python scripts/08_go_arounds.py                  # all steps
    python scripts/08_go_arounds.py --skip-download  # reuse data/adsblol/
"""
# Permet d'écrire « Path | None » dans les annotations de type.
from __future__ import annotations

# argparse : lit l'option --skip-download de la ligne de commande.
import argparse
# gzip : certaines traces sont compressées individuellement.
import gzip
# importlib : importe 04_figures.py, dont le nom commence par un chiffre.
import importlib
# subprocess : lance curl, qui télécharge l'archive du jour.
import subprocess
import sys
# tarfile : lit l'archive .tar au fil de l'eau, sans l'écrire sur le disque.
import tarfile
# Pool : répartit la lecture des traces sur 2 processus (2 cœurs).
from multiprocessing import Pool
from pathlib import Path

import numpy as np
# orjson : lecture JSON beaucoup plus rapide que le module json standard.
import orjson
import pandas as pd
# chi2 : sert à calculer l'intervalle de confiance d'un taux d'événements rares.
from scipy.stats import chi2

# Racine du repo, puis dossiers de données (non versionnés) et de résultats.
ROOT = Path(__file__).resolve().parents[1]
DAYS_DIR = ROOT / "data" / "adsblol"
PROCESSED = ROOT / "data" / "processed"
# Rend importables les autres scripts du dossier scripts/.
sys.path.insert(0, str(ROOT / "scripts"))

# Adresse des fichiers quotidiens publiés par ADSB.lol sur GitHub (licence ODbL).
RELEASES = "https://github.com/adsblol/globe_history_2025/releases/download"
# Les 30 jours de l'échantillon : un tous les 12 jours, de janvier à décembre 2025.
SAMPLE = ["2025-01-06", "2025-01-17", "2025-01-30", "2025-02-11", "2025-02-23", "2025-03-07",
          "2025-03-19", "2025-03-31", "2025-04-12", "2025-04-24", "2025-05-06", "2025-05-18",
          "2025-05-27", "2025-06-12", "2025-06-23", "2025-07-05", "2025-07-17", "2025-07-29",
          "2025-08-10", "2025-08-22", "2025-09-03", "2025-09-15", "2025-09-27", "2025-10-09",
          "2025-10-21", "2025-11-02", "2025-11-14", "2025-11-26", "2025-12-08", "2025-12-20"]
# 18/01, 30/05 and 11/06 have no published file: replaced by 17/01, 27/05 and 12/06.

# Paramètres : point de référence de l'aéroport, zone gardée (~40 NM autour),
# altitude maximale, et seuils de détection.
REF = (43.6584, 7.2159)                 # LFMN reference point
BOX = (43.0, 44.3, 6.3, 8.1)            # lat min, lat max, lon min, lon max (about 40 NM)
MAX_ALT = 10_000                        # ft, points kept below this altitude
# Un trou de plus de 20 min dans la trace d'un avion = un autre vol.
GAP_S = 1200                            # s, a longer gap starts a new flight
# Une remontée de plus de 800 ft au-dessus du point bas = remise de gaz.
CLIMB_FT = 800                          # ft, climb above the lowest point = go-around
# … confirmée sur 3 points de suite, pour ignorer un point d'altitude aberrant.
SUSTAIN = 3                             # consecutive points above that climb
# Arrivées IFR 2025 à Nice (EUROCONTROL) : sert à extrapoler à l'année.
ARRIVALS_2025 = 75_676                  # IFR arrivals at Nice in 2025 (EUROCONTROL)
# Fourchette publiée pour 20 grands aéroports européens, tracée en fond de la fig11.
EUROPE_RANGE = (1.5, 6.0)               # go-arounds per 1,000 landings, 20 large European
                                        # airports (Figuet et al., OpenSky Symposium 2023)


# --------------------------------------------------------------------------- #
# 1. Download: stream one day's archive and keep the points near Nice
# --------------------------------------------------------------------------- #
# Pour une trace (un avion, une journée), garde les points proches de Nice.
def _points_near_nice(raw: bytes) -> list[tuple]:
    """One aircraft-day trace (readsb trace_full JSON) -> its points inside BOX."""
    try:
        # 1f 8b = signature d'un fichier gzip : on décompresse si besoin.
        if raw[:2] == b"\x1f\x8b":
            raw = gzip.decompress(raw)
        trace = orjson.loads(raw)
    except Exception:                    # a damaged file in the archive: skip it
        return []
    # timestamp = heure de départ de la trace ; chaque point donne un décalage en s.
    t0, icao = trace["timestamp"], trace["icao"]
    rows = []
    # Un point = [décalage, lat, lon, altitude, vitesse sol, cap, drapeaux, …].
    for p in trace["trace"]:
        lat, lon, alt = p[1], p[2], p[3]
        if lat is None or not (BOX[0] <= lat <= BOX[1] and BOX[2] <= lon <= BOX[3]):
            continue
        # L'altitude vaut le texte « ground » quand l'avion est au sol.
        ground = alt == "ground"
        if not ground and (alt is None or alt > MAX_ALT):
            continue
        # Le 9e élément, quand il existe, contient l'indicatif du vol.
        info = p[8] if isinstance(p[8], dict) else {}
        rows.append((icao, t0 + p[0], lat, lon, 0 if ground else alt, ground,
                     p[4], p[5], info.get("flight")))
    return rows


# Parcourt l'archive et renvoie le contenu brut de chaque fichier de trace.
def _trace_files(archive: tarfile.TarFile):
    for member in archive:
        if member.isfile() and "trace_full" in member.name:
            yield archive.extractfile(member).read()


# Télécharge un jour, ne garde que Nice, enregistre un petit fichier parquet.
def download_day(day: str) -> Path | None:
    """Download one day (split archive .tar.aa, .tar.ab...) and keep the points near Nice."""
    out = DAYS_DIR / f"nice_{day.replace('-', '')}.parquet"
    # Déjà fait : on ne retélécharge pas (le script peut être relancé).
    if out.exists():
        return out
    # Nom de la publication du jour, ex. v2025.07.15-planes-readsb-prod-0.
    tag = f"v{day.replace('-', '.')}-planes-readsb-prod-0"
    # L'archive est découpée en morceaux de 2 Go : .tar.aa, .tar.ab, …
    parts = [f"{RELEASES}/{tag}/{tag}.tar.{s}" for s in ("aa", "ab", "ac", "ad")]
    # curl concatenates the parts into one stream; a missing part ends the stream
    # curl met les morceaux bout à bout ; le premier morceau absent arrête la chaîne.
    cmd = " ; ".join(f"curl -sfL {url} || exit 0" for url in parts)
    # Le flux téléchargé arrive directement dans Python, sans fichier intermédiaire.
    proc = subprocess.Popen(["bash", "-c", cmd], stdout=subprocess.PIPE)
    rows: list[tuple] = []
    try:
        # Mode « r| » : lecture en flux ; les traces sont traitées en parallèle.
        with tarfile.open(fileobj=proc.stdout, mode="r|") as archive, Pool(2) as pool:
            for r in pool.imap_unordered(_points_near_nice, _trace_files(archive), chunksize=64):
                rows.extend(r)
    # Archive vide ou absente : ce jour n'a pas été publié.
    except tarfile.ReadError:
        print(f"  {day}: no file published")
        return None
    finally:
        proc.wait()
    # Un tableau : une ligne par point gardé.
    df = pd.DataFrame(rows, columns=["icao", "t", "lat", "lon", "alt", "ground",
                                     "gs", "track", "callsign"])
    # L'indicatif n'est pas répété sur chaque point : on le propage dans chaque avion.
    df["callsign"] = df.groupby("icao")["callsign"].transform(lambda s: s.ffill().bfill())
    DAYS_DIR.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out, index=False)
    print(f"  {day}: {len(df):,} points, {df.icao.nunique()} aircraft")
    return out


# --------------------------------------------------------------------------- #
# 2. Detection
# --------------------------------------------------------------------------- #
# Distance à l'aéroport en milles nautiques (1° de latitude = 60 NM), approximation plane.
def dist_nm(lat, lon):
    return np.hypot((lat - REF[0]) * 60, (lon - REF[1]) * 60 * np.cos(np.radians(REF[0])))


# Piste d'atterrissage déduite du cap de l'avion en finale.
def runway_of(track: float) -> str:
    """Runway 04 final: heading about 044. Runway 22: about 224, or 250-320 in the last
    turn of the arrivals coming from the east along the coast."""
    if pd.isna(track):
        return "?"
    return "22" if 150 <= track < 330 else "04"


# Cherche une remise de gaz dans une arrivée : renvoie l'indice du point bas, ou None.
def find_go_around(xa: pd.DataFrame, k0: int, t_land: float) -> int | None:
    """Index of the lowest point before a go-around, or None.

    After the first low point on final, the aircraft climbs more than CLIMB_FT above its
    lowest altitude, for SUSTAIN points in a row, within 10 NM, before touching down."""
    # run_min = altitude la plus basse vue jusqu'ici ; above = points consécutifs
    # au-dessus de run_min + 800 ft.
    run_min, k_min, above = np.inf, None, 0
    for k in range(k0, len(xa)):
        # Arrivé au toucher des roues sans remontée : pas de remise de gaz.
        if not np.isnan(t_land) and xa.t[k] >= t_land:
            return None
        a = xa.alt[k]
        if a < run_min:
            run_min, k_min, above = a, k, 0
        # Remontée nette, encore près de l'aéroport : on compte les points.
        elif a - run_min > CLIMB_FT and xa.d_nm[k] < 10:
            above += 1
            if above >= SUSTAIN:
                break
        else:
            above = 0
    else:
        return None
    # Filters, each one set after checking the rejected cases by eye:
    # Filtres fixés après examen des cas rejetés : point bas vu en continu (sinon
    # l'avion s'est posé puis est reparti), en finale, et à une vitesse d'avion.
    seen_low = k_min > 0 and xa.t[k_min] - xa.t[k_min - 1] < 60   # else: landed, took off again
    on_final = xa.d_nm[k_min] < 5
    aeroplane = xa.gs[k_min] >= 100                                 # helicopters, water bombers
    return k_min if seen_low and on_final and aeroplane else None


# Pour un jour : liste des arrivées et des remises de gaz, avec leurs caractéristiques.
def detect_day(path: Path) -> tuple[list[dict], list[dict]]:
    df = pd.read_parquet(path).sort_values(["icao", "t"])
    df["d_nm"] = dist_nm(df.lat, df.lon)
    # Numéro de vol : on change de vol quand la trace s'interrompt plus de 20 min.
    df["flight"] = (df.groupby("icao").t.diff() > GAP_S).cumsum()
    day = path.stem[-8:]
    arrivals, gas = [], []
    for (icao, _), x in df.groupby(["icao", "flight"]):
        callsign = (x.callsign.dropna().iloc[0].strip() if x.callsign.notna().any() else "")
        # Les vols de calibration de l'ILS font des passages bas répétés : exclus.
        if callsign.startswith("CALIBRA"):                          # ILS calibration flights
            continue
        xa = x[~x.ground].reset_index(drop=True)
        # Arrivée = passage sous 1 500 ft à moins de 6 NM, après avoir été au-dessus
        # de 3 000 ft (ce qui écarte les départs et la plupart des hélicoptères).
        low = xa[(xa.d_nm < 6) & (xa.alt < 1500)]
        if low.empty:
            continue
        k0 = low.index[0]
        if k0 == 0 or xa.alt[:k0].max() < 3000:                    # not an arrival
            continue
        # Premier point au sol près de l'aéroport = toucher des roues (s'il est capté).
        touchdown = x[x.ground & (x.d_nm < 3)].t
        t_land = touchdown.iloc[0] if len(touchdown) else np.nan
        k_ga = find_go_around(xa, k0, t_land)
        if k_ga is not None:
            track = xa.track[k_ga]
        else:
            final = xa[xa.d_nm < 3]
            track = final.track.tail(5).median() if len(final) else np.nan
        row = dict(day=day, icao=icao, callsign=callsign, runway=runway_of(track),
                   go_around=k_ga is not None)
        arrivals.append(row)
        if k_ga is None:
            continue
        # Durée et distance du surplus de vol : du point bas jusqu'au second atterrissage.
        t_ga = xa.t[k_ga]
        end = t_land if not np.isnan(t_land) else xa.t.iloc[-1]
        after = xa[(xa.t >= t_ga) & (xa.t <= end)]
        flown = np.hypot(np.diff(after.lat) * 60,
                         np.diff(after.lon) * 60 * np.cos(np.radians(REF[0]))).sum()
        gas.append(dict(row, t_ga=int(t_ga), alt_min_ft=int(xa.alt[k_ga]),
                        dist_ga_nm=round(xa.d_nm[k_ga], 1),
                        duration_min=round((end - t_ga) / 60, 1), distance_nm=round(flown, 1)))
    return arrivals, gas


# --------------------------------------------------------------------------- #
# 3. Fuel
# --------------------------------------------------------------------------- #
# Carburant brûlé pendant la remise de gaz, avec le modèle OpenAP.
def go_around_fuel_kg(track: pd.DataFrame) -> float:
    """Fuel burnt from the go-around to the end of the second approach (OpenAP).

    Without the go-around the aircraft would have landed within seconds, so this is the
    extra fuel. Assumptions: A320 for every flight, mass 90 % of MLW, ground speed used as
    true airspeed (wind ignored)."""
    from openap import FuelFlow, prop
    mass = 0.9 * prop.aircraft("a320")["mlw"]
    flow = FuelFlow("a320")
    track = track.sort_values("t")
    # Pas de temps, vitesse verticale (ft/min) et débit carburant (kg/s) entre points.
    dt = np.diff(track.t.values)
    vs = np.diff(track.alt.values) / np.maximum(dt, 1) * 60            # ft/min
    ff = flow.enroute(mass=mass, tas=track.gs.values[:-1],
                      alt=track.alt.values[:-1].clip(0), vs=vs)        # kg/s
    # Carburant total = somme des débits × durées.
    return float(np.nansum(np.asarray(ff) * dt))


# Taux pour 1 000 arrivées et intervalle exact à 95 % (loi de Poisson) : avec peu
# d'événements, l'incertitude est grande et il faut la montrer.
def rate_per_1000(k: int, n: int) -> tuple[float, float, float]:
    """Rate of rare events with its exact 95 % Poisson interval."""
    lo = chi2.ppf(0.025, 2 * k) / 2 if k else 0.0
    hi = chi2.ppf(0.975, 2 * k + 2) / 2
    return 1000 * k / n, 1000 * lo / n, 1000 * hi / n


# --------------------------------------------------------------------------- #
# 4. Figures
# --------------------------------------------------------------------------- #
# Figure 10 : profil d'altitude de la remise de gaz de durée médiane.
def fig10_example(gas: pd.DataFrame, figs) -> None:
    """The go-around closest to the median duration, as an altitude profile."""
    plt = figs.plt
    ga = gas.loc[(gas.duration_min - gas.duration_min.median()).abs().idxmin()]
    df = pd.read_parquet(DAYS_DIR / f"nice_{ga.day}.parquet")
    x = df[(df.icao == ga.icao) & ~df.ground].sort_values("t")
    x = x[(x.t > ga.t_ga - 480) & (x.t < ga.t_ga + ga.duration_min * 60 + 30)]
    minutes = (x.t - ga.t_ga) / 60

    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.plot(minutes, x.alt, color=figs.ACCENT, lw=2)
    # Ligne pointillée : l'altitude imposée après remise de gaz.
    ax.axhline(3000, color=figs.INK_2, lw=1, ls=(0, (4, 3)))
    ax.text(minutes.max(), 3080, "« maintain 3000 ft »", ha="right", va="bottom",
            fontsize=10, color=figs.INK_2)
    # Altitude lue sur le palier : l'ADS-B donne une altitude-pression (calée sur
    # 1013 hPa), d'où un petit écart avec les 3 000 ft de la carte.
    plateau = x[(x.t > ga.t_ga + 120) & (x.t < ga.t_ga + 300)].alt.median()
    ax.text(5, plateau - 120, f"lu à {figs.fr(round(plateau, -1))} ft en altitude-pression\n"
            "(l'écart vient du calage altimétrique)", ha="center", va="top",
            fontsize=8.5, color=figs.INK_2)
    ax.annotate("remise de gaz", xy=(0, ga.alt_min_ft), xytext=(-4.5, 700),
                fontsize=10, color=figs.INK, arrowprops=dict(arrowstyle="->", color=figs.INK_2))
    ax.set_xlabel("minutes depuis la remise de gaz")
    ax.set_ylabel("altitude (ft)")
    ax.set_ylim(0, max(4500, x.alt.max() + 300))
    figs.titles(ax, f"Une remise de gaz à Nice : {figs.fr(ga.duration_min, 0)} minutes de vol en plus",
                f"Arrivée réelle du {ga.day[6:]}/{ga.day[4:6]}/{ga.day[:4]}, piste {ga.runway} "
                "(données ADS-B, ADSB.lol)")
    figs.save(fig, "fig10_remise_de_gaz.png")


# Figure 11 : taux par piste avec leur intervalle, sur fond de fourchette européenne.
def fig11_rates(arr: pd.DataFrame, figs) -> None:
    plt = figs.plt
    rows = [("Piste 04", arr[arr.runway == "04"]), ("Piste 22", arr[arr.runway == "22"]),
            ("Nice, toutes pistes", arr)]
    fig, ax = plt.subplots(figsize=(9, 3.9))
    # Bande grise : fourchette des grands aéroports européens.
    ax.axvspan(*EUROPE_RANGE, color=figs.GRID, alpha=0.8, lw=0)
    ax.text(np.mean(EUROPE_RANGE), 2.62, "fourchette observée sur 20\ngrands aéroports européens",
            ha="center", va="bottom", fontsize=9, color=figs.INK_2)
    for y, (label, sub) in enumerate(rows):
        r, lo, hi = rate_per_1000(int(sub.go_around.sum()), len(sub))
        # Une seule couleur d'accent : la piste 22, qui porte le message.
        color = figs.ACCENT if label == "Piste 22" else figs.INK_2
        ax.plot([lo, hi], [y, y], color=color, lw=2, solid_capstyle="round")
        ax.plot(r, y, "o", ms=9, color=color)
        ax.text(hi + 0.4, y, f"{figs.fr(r, 1)} ‰  ({int(sub.go_around.sum())} sur {figs.fr(len(sub))})",
                va="center", fontsize=9.5, color=figs.INK)
    ax.set_yticks(range(len(rows)), [label for label, _ in rows])
    ax.set_ylim(-0.6, 3.2)
    ax.set_xlim(0, 26)
    ax.set_xlabel("remises de gaz pour 1 000 arrivées (point : estimation ; trait : intervalle à 95 %)")
    ax.grid(axis="y", visible=False)
    # Titre calculé à partir des données, pas écrit à la main.
    ratio = (rate_per_1000(int(rows[1][1].go_around.sum()), len(rows[1][1]))[0]
             / rate_per_1000(int(rows[0][1].go_around.sum()), len(rows[0][1]))[0])
    figs.titles(ax, f"{figs.fr(ratio, 0)} fois plus de remises de gaz en piste 22 qu'en piste 04",
                "Nice, 30 jours de 2025 répartis sur l'année, données ADSB.lol")
    figs.save(fig, "fig11_taux_par_piste.png")


# --------------------------------------------------------------------------- #
# Enchaîne les 4 étapes et affiche les chiffres clés du README.
def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--skip-download", action="store_true")
    args = parser.parse_args()

    # Étape 1 (longue : ~1 à 2 min par jour).
    if not args.skip_download:
        print("1. Download (about 3.5 GB per day, read as a stream)")
        for day in SAMPLE:
            download_day(day)

    # Étape 2 : tous les jours téléchargés.
    print("2. Detection")
    arrivals, gas = [], []
    for path in sorted(DAYS_DIR.glob("nice_*.parquet")):
        a, g = detect_day(path)
        arrivals += a
        gas += g
    arr, gas = pd.DataFrame(arrivals), pd.DataFrame(gas)

    # Étape 3 : carburant de chaque remise de gaz.
    print("3. Fuel")
    fuel = []
    for _, ga in gas.iterrows():
        df = pd.read_parquet(DAYS_DIR / f"nice_{ga.day}.parquet")
        seg = df[(df.icao == ga.icao) & ~df.ground & (df.t >= ga.t_ga)
                 & (df.t <= ga.t_ga + ga.duration_min * 60)]
        fuel.append(round(go_around_fuel_kg(seg)))
    gas["fuel_kg"] = fuel
    PROCESSED.mkdir(parents=True, exist_ok=True)
    # Tables de résultats (non versionnées, dans data/processed/).
    arr.to_csv(PROCESSED / "arrivals_ga.csv", index=False)
    gas.to_csv(PROCESSED / "go_arounds.csv", index=False)

    # Chiffres clés : taux global et par piste, durée, carburant, extrapolation 2025
    # (estimation, puis bornes basse et haute de l'intervalle).
    print("\nKey numbers")
    print(f"  days: {arr.day.nunique()}  arrivals: {len(arr):,}  go-arounds: {len(gas)}")
    for label, sub in [("all", arr), ("04", arr[arr.runway == "04"]), ("22", arr[arr.runway == "22"])]:
        r, lo, hi = rate_per_1000(int(sub.go_around.sum()), len(sub))
        print(f"  {label:>3}: {int(sub.go_around.sum())}/{len(sub)} = {r:.1f} per 1,000 "
              f"(95 % interval {lo:.1f}-{hi:.1f})")
    print(f"  median duration {gas.duration_min.median():.1f} min, "
          f"distance {gas.distance_nm.median():.0f} NM, fuel {gas.fuel_kg.median():.0f} kg")
    r, lo, hi = rate_per_1000(len(gas), len(arr))
    for name, v in (("estimate", r), ("low", lo), ("high", hi)):
        n = v / 1000 * ARRIVALS_2025
        t = n * gas.fuel_kg.median() / 1000
        # CO2 = carburant × 3,16 (facteur standard du kérosène).
        print(f"  2025 {name:>8}: {n:.0f} go-arounds, {t:.0f} t fuel, {t * 3.16:.0f} t CO2")

    # Étape 4 : les deux figures du README.
    print("4. Figures")
    figs = importlib.import_module("04_figures")
    fig10_example(gas, figs)
    fig11_rates(arr, figs)


# Point d'entrée quand on lance « python scripts/08_go_arounds.py ».
if __name__ == "__main__":
    main()
