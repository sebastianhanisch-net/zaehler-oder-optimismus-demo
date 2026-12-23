"""Rechenkern der Demo auf dem gemeinsamen Kern der Reihe (ek_*.py, rw_rng.py; wörtlich kopiert, nicht ändern).

Hier stehen die Aufgaben, die Antriebe mit ihren Rastern, der erste Besuch eines Felds (Reiter 1) und die Spur eines Laufs.
Alle Zahlen sind Schritte in der Umgebung. "Gelöst" heißt: die Politik ist zum ersten Mal gut (mindestens 95 % vom Bestwert),
nachdem die Belohnung schon einmal gesehen wurde."""

from itertools import product

from ek_bonus import bonus_lauf
from ek_lerner import q_lauf
from ek_raster import AUFGABEN, RASTER, einzellauf
from ek_welt import GAMMA, gang

# ---------------------------------------------------------------------------------------------------------------- Live-Lauf (Reiter 1)

LIVE_L = 12
LIVE_P = 0.0
LIVE_ALPHA = 1.0
LIVE_SEED = 3000
LIVE_BUDGET = 20_000


def erster_besuch(q0, beta, alpha=LIVE_ALPHA):
    """(Wert der probierten Aktion, Wert der unprobierten Aktion) nach dem ersten Versuch in einem Feld.

    Dieselbe Rechnung wie im Lerner: Q + alpha * (r + gamma * max Q(Folgefeld) - Q), mit r = beta/sqrt(1) und max Q(Folgefeld) = q0
    (im Folgefeld ist noch eine Aktion unprobiert). Keine Belohnung aus der Aufgabe."""
    probiert = q0
    probiert += alpha * (beta + GAMMA * q0 - probiert)
    return probiert, q0


def schwelle(q0):
    """Bonus, ab dem die probierte Aktion nach dem ersten Versuch mindestens so gut aussieht wie die unprobierte: (1 - gamma) * Q0."""
    return (1.0 - GAMMA) * q0


def spur(q0, beta, L=LIVE_L, seed=LIVE_SEED, budget=LIVE_BUDGET, alpha=LIVE_ALPHA):
    """Ein Lauf im Gang (ohne Rutschen) mit Zählbonus beta/sqrt(N) und Startwert q0.

    Rückgabe: dict mit dem Ergebnis des Kerns (geloest_nach, treffer) und "feld": das Feld (ab 1) vor jedem Schritt."""
    eintraege = []
    erg = q_lauf(gang(L, LIVE_P, seed), seed, budget, alpha, q0=q0, beta=beta, bonus="zahl", spur=eintraege)
    erg["feld"] = [s + 1 for _, s, _, _, _, _ in eintraege]
    erg["werte"] = [wert for _, _, _, _, _, wert in eintraege]
    erg["budget"] = budget
    return erg


# ---------------------------------------------------------------------------------------------------------------- Aufgaben

AUFGABE_NAMEN = {
    "gang8": "Gang, 8 Felder",
    "gang12": "Gang, 12 Felder",
    "gang16": "Gang, 16 Felder",
    "gang12p": "Gang, 12 Felder, mit Rutschen",
    "lager2": "Lager, 2 Räume",
    "lager2p": "Lager, 2 Räume, mit Rutschen",
    "lager3": "Lager, 3 Räume",
}
ANTRIEB_AUFGABEN = {
    "gang8": (("gang", 8, 0.0), 100_000),
    "gang12": AUFGABEN["gang12"],
    "gang16": (("gang", 16, 0.0), 400_000),
    "gang12p": AUFGABEN["gang12p"],
    "lager2": AUFGABEN["lager2"],
    "lager2p": AUFGABEN["lager2p"],
    "lager3": AUFGABEN["lager3"],
}
AUFGABE_LISTE = tuple(ANTRIEB_AUFGABEN)
# Aufgaben, die auch andere Demos der Reihe rechnen (gleiches Raster, gleiche Zahl).
GEMEINSAME_AUFGABEN = ("gang12", "gang12p", "lager2", "lager2p", "lager3")

# Karte Startwert x Bonus (Reiter 2): (Gang-Länge, Rutschen, alpha)
KARTEN = {
    "gang8": (8, 0.0, 1.0),
    "gang12": (12, 0.0, 1.0),
    "gang12p": (12, 0.1, 0.5),
}
KARTE_Q0 = (0.0, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0)
KARTE_BETA = (0.0, 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0)
KARTE_BUDGET = 20_000


def karte_lauf(aufgabe, q0, beta, seed):
    L, p, alpha = KARTEN[aufgabe]
    return bonus_lauf(("gang", L, p), seed, KARTE_BUDGET, alpha, q0=q0, beta=beta)


# ---------------------------------------------------------------------------------------------------------------- Antriebe

ALPHA = (1.0, 0.5, 0.3, 0.1)


def _raster(**achsen):
    namen = list(achsen)
    return [dict(zip(namen, werte)) for werte in product(*(achsen[n] for n in namen))]


ANTRIEBE = ("eps", "opt", "zahl", "zeit", "zahl0", "wahl0", "wahl", "zahleps", "zeiteps")
ANTRIEB_NAMEN = {
    "eps": "Nur Würfeln (ε)",
    "opt": "Startwert allein",
    "zahl": "Startwert + Zählbonus",
    "zeit": "Startwert + Zeitbonus (Kontrolle)",
    "zahl0": "Zählbonus ohne Startwert",
    "wahl0": "Wahlbonus ohne Startwert",
    "wahl": "Wahlbonus + Startwert",
    "zahleps": "Zählbonus + ε, ohne Startwert",
    "zeiteps": "Zeitbonus + ε, ohne Startwert (Kontrolle)",
}
ANTRIEBE_HAUPT = ("eps", "opt", "zahl", "zeit", "zahl0", "wahl0")          # Balken in Reiter 3
ANTRIEBE_REST = ("wahl", "zahleps", "zeiteps")                             # im Fachteil

# Nachmessung: dieselben gewählten Einstellungen auf 300 weiteren Läufen (nicht zum Abstimmen benutzt).
NACH_SEEDS = range(5000, 5300)
NACH_ANTRIEBE = ("opt", "zahl", "zeit")

BASIS_RASTER = {
    "eps": RASTER["eps"],
    "opt": RASTER["opt"],
    "zahl": RASTER["zahl"],
    "zeit": RASTER["zeit"],
    "wahl": RASTER["wahl"],
    "zahl0": _raster(alpha=ALPHA, beta=(0.001, 0.01, 0.1, 1.0, 10.0)),
    "wahl0": _raster(alpha=ALPHA, cw=(0.01, 0.1, 1.0, 10.0, 100.0)),
    "zahleps": _raster(alpha=ALPHA, beta=(0.001, 0.01, 0.1, 1.0), eps=(0.03, 0.1, 0.3, 0.5, 1.0)),
    "zeiteps": _raster(alpha=ALPHA, beta=(0.001, 0.01, 0.1, 1.0), eps=(0.03, 0.1, 0.3, 0.5, 1.0)),
}

# Reihenfolge, in der ein Raster am Rand erweitert wird; alpha = 1 und eps = 1 sind natürliche Grenzen.
FOLGE = {
    "alpha": (0.03, 0.05, 0.1, 0.3, 0.5, 1.0),
    "q0": (0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0, 300.0, 1000.0),
    "beta": (0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0, 30.0),
    "cw": (0.001, 0.01, 0.1, 1.0, 10.0, 100.0, 1000.0),
    "eps": (0.0, 0.001, 0.003, 0.01, 0.03, 0.1, 0.2, 0.3, 0.5, 0.7, 1.0),
}
NATUERLICHE_GRENZE = {("alpha", 1.0), ("eps", 1.0), ("eps", 0.0)}


def am_rand(raster, cfg):
    """[(Name, Wert, 'oben'|'unten')]: Parameter von `cfg`, die am Rand des Rasters liegen (natürliche Grenzen zählen nicht)."""
    funde = []
    for name, wert in cfg.items():
        werte = sorted({c[name] for c in raster})
        if len(werte) < 2 or (name, wert) in NATUERLICHE_GRENZE:
            continue
        if wert == werte[-1]:
            funde.append((name, wert, "oben"))
        elif wert == werte[0]:
            funde.append((name, wert, "unten"))
    return funde


def erweitern(raster, funde):
    """Raster um den nächsten Wert der Folge jenseits jedes Randwerts vergrößern (Produkt mit den übrigen Achsen).

    Rückgabe (neues Raster, ob etwas dazukam). Die alten Einträge bleiben vorn, also gewinnt bei Gleichstand der alte."""
    neu, geaendert = list(raster), False
    for name, wert, seite in funde:
        folge = FOLGE[name]
        weiter = [x for x in folge if x > wert] if seite == "oben" else [x for x in reversed(folge) if x < wert]
        if not weiter:
            continue
        naechster = weiter[0]
        rest = []
        for c in neu:
            d = {k: v for k, v in c.items() if k != name}
            if d not in rest:
                rest.append(d)
        for d in rest:
            eintrag = dict(d, **{name: naechster})
            eintrag = {k: eintrag[k] for k in neu[0]}
            if eintrag not in neu:
                neu.append(eintrag)
                geaendert = True
    return neu, geaendert


def antriebslauf(antrieb, cfg, spec, seed, budget):
    """Ein Lauf eines Antriebs mit Einstellung `cfg` (die geteilten Antriebe laufen wie im Kern, ek_raster.einzellauf)."""
    if antrieb in ("eps", "opt", "zahl", "zeit", "wahl"):
        return einzellauf(antrieb, cfg, spec, seed, budget)
    if antrieb in ("zahl0", "wahl0", "zahleps"):
        return bonus_lauf(spec, seed, budget, **cfg)
    if antrieb == "zeiteps":
        return bonus_lauf(spec, seed, budget, zeit=True, **cfg)
    raise ValueError(antrieb)
