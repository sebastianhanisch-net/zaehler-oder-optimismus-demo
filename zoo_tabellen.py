"""Die vorgerechneten Ergebnisse (erzeugt von tools/zoo_messen.py) und die Zählungen, die Texte und Tests daraus bilden."""

import csv
import math
from functools import lru_cache
from pathlib import Path

import zoo_core as K

ROOT = Path(__file__).resolve().parent


def zahl_oder_nie(text):
    return math.inf if text == "nie" else float(text)


def liste(text):
    return [None if x == "-" else int(x) for x in text.split()]


def _lies(name):
    with open(ROOT / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


@lru_cache(maxsize=None)
def antriebe():
    """{(aufgabe, antrieb, variante): Zeile}; variante "final" (nach Randerweiterung) oder "basis" (ohne, nur wenn abweichend)."""
    out = {}
    for z in _lies("zoo_antriebe.csv"):
        zeile = dict(z)
        zeile["cfg"] = {k: float(z[k]) for k in ("alpha", "q0", "beta", "cw", "eps") if z[k] != ""}
        zeile["median"] = zahl_oder_nie(z["median"])
        zeile["tune_median"] = zahl_oder_nie(z["tune_median"])
        zeile["nie"] = int(z["nie"])
        zeile["tune_nie"] = int(z["tune_nie"])
        zeile["geloest_nach"] = liste(z["geloest_nach"])
        out[(z["aufgabe"], z["antrieb"], z["variante"])] = zeile
    return out


def zelle(aufgabe, antrieb):
    return antriebe()[(aufgabe, antrieb, "final")]


def basis(aufgabe, antrieb):
    """Ergebnis mit dem Raster ohne Randerweiterung (gleich `zelle`, wenn die Erweiterung nichts änderte)."""
    return antriebe().get((aufgabe, antrieb, "basis")) or zelle(aufgabe, antrieb)


@lru_cache(maxsize=None)
def karte():
    """{(aufgabe, q0, beta): Zeile}."""
    out = {}
    for z in _lies("zoo_karte.csv"):
        zeile = dict(z, median=zahl_oder_nie(z["median"]), nie=int(z["nie"]), geloest_nach=liste(z["geloest_nach"]))
        out[(z["aufgabe"], float(z["q0"]), float(z["beta"]))] = zeile
    return out


@lru_cache(maxsize=None)
def saetze():
    return _lies("zoo_saetze.csv")


@lru_cache(maxsize=None)
def nachmessung():
    """{(aufgabe, antrieb): Zeile}: die gewählten Einstellungen auf 300 weiteren Läufen."""
    return {(z["aufgabe"], z["antrieb"]): dict(z, median=zahl_oder_nie(z["median"]), nie=int(z["nie"]), geloest_nach=liste(z["geloest_nach"]))
            for z in _lies("zoo_nachmessung.csv")}


# ---------------------------------------------------------------------------------------------------------------- Zählungen: Karte

GRENZE_TOL = 1e-12


def unter_der_linie(q0, beta):
    """Bonus unter der Linie beta = Q0/100 (strikt, Grenzfälle zählen nicht)."""
    return q0 > 0 and beta < K.schwelle(q0) - GRENZE_TOL


def deutlich_ueber_der_linie(q0, beta):
    """Bonus mindestens das Dreifache der Linie (nur Startwerte über 0)."""
    return q0 > 0 and beta >= 3 * K.schwelle(q0) - GRENZE_TOL


def karten_zaehlung(aufgabe):
    zellen = karte()
    ref = {q0: zellen[(aufgabe, q0, 0.0)] for q0 in K.KARTE_Q0}
    unter, ueber, ohne_start, ohne_bonus = [], [], [], []
    for q0 in K.KARTE_Q0:
        for beta in K.KARTE_BETA:
            z = zellen[(aufgabe, q0, beta)]
            if beta > 0 and unter_der_linie(q0, beta):          # ohne Bonus wäre die Zelle der Vergleich selbst
                unter.append((q0, beta, z))
            if deutlich_ueber_der_linie(q0, beta):
                ueber.append((q0, beta, z))
            if q0 == 0 and beta > 0:
                ohne_start.append((q0, beta, z))
            if q0 > 0 and beta == 0:
                ohne_bonus.append((q0, beta, z))

    def faktor(q0, z):
        r = ref[q0]["median"]
        return z["median"] / r if math.isfinite(r) else math.nan

    return {
        "unter": len(unter),
        "unter_alle_geloest": sum(z["nie"] == 0 for _, _, z in unter),
        "unter_max_nie": max(z["nie"] for _, _, z in unter),
        "unter_hoechstens_1_25": sum(faktor(q, z) <= 1.25 for q, _, z in unter),
        "unter_max_faktor": max(faktor(q, z) for q, _, z in unter),
        "unter_min_faktor": min(faktor(q, z) for q, _, z in unter),
        "ueber": len(ueber),
        "ueber_langsam": sum(faktor(q, z) >= 3 or z["nie"] >= 15 for q, _, z in ueber),
        "ueber_nie": sum(z["nie"] == 30 for _, _, z in ueber),
        "ohne_start": len(ohne_start),
        "ohne_start_nie_min": min(z["nie"] for _, _, z in ohne_start),
        "ohne_start_nie_max": max(z["nie"] for _, _, z in ohne_start),
        "ohne_start_beta0_nie": zellen[(aufgabe, 0.0, 0.0)]["nie"],
    }


def bester_gewinn_durch_bonus(aufgabe):
    """Für jeden Startwert über 0: bestes beta > 0 gegen beta = 0 (Median, nur Zellen ohne Ausfall). Rückgabe {q0: Anteil Gewinn}."""
    zellen = karte()
    out = {}
    for q0 in K.KARTE_Q0:
        if q0 == 0:
            continue
        ref = zellen[(aufgabe, q0, 0.0)]
        kandidaten = [zellen[(aufgabe, q0, b)]["median"] for b in K.KARTE_BETA if b > 0 and zellen[(aufgabe, q0, b)]["nie"] <= ref["nie"]]
        if not math.isfinite(ref["median"]) or not kandidaten:
            continue
        out[q0] = 1.0 - min(kandidaten) / ref["median"]
    return out


# ---------------------------------------------------------------------------------------------------------------- Zählungen: Antriebe

def faktor(aufgabe, schneller, langsamer):
    """Wie viel Mal so viele Schritte braucht `langsamer` wie `schneller` (Median); inf, wenn `langsamer` nie löst, nan, wenn keiner löst."""
    a, b = zelle(aufgabe, schneller)["median"], zelle(aufgabe, langsamer)["median"]
    if math.isinf(a):
        return math.nan if math.isinf(b) else 0.0
    return b / a
