"""Unabhängige Rechenwege: (1) Satz A als Vorhersage je Zufalls-Seed, (2) Satz B als vollständige Aufzählung in Brüchen,
(3) ein eigener, schlicht geschriebener Lerner mit allen Antrieben, der "gelöst" durch exaktes Auswerten der gierigen Politik
(Wertiteration) entscheidet, gegen den Kern-Lerner."""

import math
from fractions import Fraction

import numpy as np
import pytest

import zoo_core as K
import zoo_saetze as S
from ek_bonus import bonus_lauf
from ek_welt import GAMMA, STROM_EPS, STROM_RUTSCH, STROM_TIE, STROM_ZUFALL, gang, lager
from rw_rng import uniform


# ---------------------------------------------------------------------------------------------------------------- Satz A und B

@pytest.mark.parametrize("L", [2, 4, 6, 8])
@pytest.mark.parametrize("beta,alpha", [(0.01, 1.0), (1.0, 0.1), (10.0, 0.5)])
def test_satz_a_je_zufalls_seed(L, beta, alpha):
    for seed in range(3000, 3300):
        r = bonus_lauf(("gang", L, 0.0), seed, 20 * L, alpha, beta=beta)
        if S.satz_a_vorhersage(L, seed):
            assert r["geloest_nach"] == L, seed
        else:
            assert r["geloest_nach"] is None and r["treffer"] is None, seed


@pytest.mark.parametrize("L", [4, 8])
def test_satz_a_gilt_auch_fuer_den_zeitbonus(L):
    for seed in range(3000, 3300):
        r = bonus_lauf(("gang", L, 0.0), seed, 20 * L, 1.0, beta=0.1, zeit=True)
        assert r["geloest_nach"] == (L if S.satz_a_vorhersage(L, seed) else None), seed


@pytest.mark.parametrize("spec", [("lager", 2, 0.0, False, False), ("lager", 2, 0.1, False, False), ("gang", 8, 0.1)])
def test_ohne_startwert_haengt_die_wahl_nicht_am_bonus(spec):
    """Nach dem ersten Versuch ist in jedem Zustand genau die probierte Aktion über null: β und die Lernrate ändern den Weg nicht."""
    for seed in (3000, 3001, 3002):
        ergebnisse = {tuple(bonus_lauf(spec, seed, 20_000, alpha, beta=beta)[k] for k in ("treffer", "geloest_nach"))
                      for alpha, beta in ((1.0, 0.001), (0.5, 0.1), (0.1, 10.0))}
        assert len(ergebnisse) == 1, (seed, ergebnisse)


@pytest.mark.parametrize("L", [1, 2, 3, 4])
def test_satz_b_aufzaehlung_in_bruechen(L):
    assert S.satz_b_exakt(L) == S.satz_b_formel(L) == Fraction(2 ** L - 1) + Fraction(L, 2)


@pytest.mark.parametrize("L,alpha,cw", [(4, 1.0, 0.1), (6, 0.1, 10.0)])
def test_satz_b_gegen_den_lerner(L, alpha, cw):
    treffer = [bonus_lauf(("gang", L, 0.0), s, 100_000, alpha, cw=cw)["treffer"] for s in range(3000, 3400)]
    mittel = sum(treffer) / len(treffer)
    se = np.std(treffer, ddof=1) / math.sqrt(len(treffer))
    assert abs(mittel - float(S.satz_b_formel(L))) < 4 * se


# ---------------------------------------------------------------------------------------------------------------- eigener Lerner

def modell(w):
    """Übergänge P[s][a][s'] und Erwartungsbelohnung R[s][a] selbst aus der Welt gebaut (mit Rutschen)."""
    S_, A, p = w.S, w.A, w.p
    P = np.zeros((S_, A, S_))
    R = np.zeros((S_, A))
    for s in range(S_):
        for a in range(A):
            anteile = {a: 1.0 - p}
            for e in (w.alt[a] if p > 0 else []):
                anteile[e] = anteile.get(e, 0.0) + p / len(w.alt[a])
            for e, gew in anteile.items():
                P[s, a, w.nxt[s][e]] += gew
                R[s, a] += gew * w.rew[s][e]
    return P, R


def wertiteration(P, R, pi=None, tol=1e-12):
    """V der Politik pi (Zeilen: Wahrscheinlichkeiten) oder V*, durch Iteration statt Gleichungssystem."""
    V = np.zeros(R.shape[0])
    while True:
        Q = R + GAMMA * (P @ V)
        neu = Q.max(axis=1) if pi is None else (pi * Q).sum(axis=1)
        if np.abs(neu - V).max() < tol:
            return neu
        V = neu


def eigener_lauf(spec, seed, budget, alpha, q0=0.0, beta=0.0, cw=None, eps=0.0, zeit=False):
    """Schlicht geschriebener Q-Lerner: erste Belohnung und Schritt, ab dem die gierige Politik gut ist."""
    if spec[0] == "gang":
        w = gang(spec[1], spec[2], seed)
    else:
        w = lager(spec[1], seed, p=spec[2])
    S_, A = w.S, w.A
    Q = [[q0] * A for _ in range(S_)]
    N = [[0] * A for _ in range(S_)]
    zahlen = {k: uniform(seed, strom, 0, np.arange(budget)) for k, strom in (("tie", STROM_TIE), ("eps", STROM_EPS), ("zuf", STROM_ZUFALL), ("rut", STROM_RUTSCH))}
    P, R = modell(w)
    ziel = 0.95 * wertiteration(P, R)[w.start]
    s, treffer, gemerkt = w.start, None, None
    for t in range(budget):
        if eps > 0 and zahlen["eps"][t] < eps:
            a = int(zahlen["zuf"][t] * A)
        else:
            auswahl = [Q[s][j] if cw is None else (math.inf if N[s][j] == 0 else Q[s][j] + cw / math.sqrt(N[s][j])) for j in range(A)]
            beste = [j for j in range(A) if auswahl[j] == max(auswahl)]
            a = beste[int(zahlen["tie"][t] * len(beste))]
        e = a
        if w.p > 0 and zahlen["rut"][t] < w.p:
            e = w.alt[a][int(zahlen["rut"][t] / w.p * len(w.alt[a]))]
        s2, r = w.nxt[s][e], w.rew[s][e]
        if r and treffer is None:
            treffer = t + 1
        N[s][a] += 1
        if beta:
            r += beta / math.sqrt(t + 1 if zeit else N[s][a])
        Q[s][a] += alpha * (r + GAMMA * max(Q[s2]) - Q[s][a])
        maske = tuple(tuple(q == max(z) for q in z) for z in Q)
        if treffer is not None and maske != gemerkt and spec[0] == "gang":
            gemerkt = maske
            if _wert(w, P, R, maske) >= ziel:
                return {"treffer": treffer, "geloest_nach": t + 1}
        s = s2
    return {"treffer": treffer, "geloest_nach": None, "maske": tuple(tuple(q == max(z) for q in z) for z in Q), "welt": w, "P": P, "R": R, "ziel": ziel}


def _wert(w, P, R, maske):
    pi = np.array(maske, float)
    pi /= pi.sum(axis=1, keepdims=True)
    return wertiteration(P, R, pi)[w.start]


ANTRIEBE = (
    dict(alpha=1.0, q0=1.0),
    dict(alpha=0.5, q0=3.0, beta=0.1),
    dict(alpha=1.0, q0=1.0, beta=0.01, zeit=True),
    dict(alpha=0.5, beta=0.1),
    dict(alpha=0.3, cw=1.0),
    dict(alpha=1.0, q0=3.0, cw=0.1),
    dict(alpha=0.5, beta=0.1, eps=0.3),
    dict(alpha=0.5, beta=0.1, eps=0.3, zeit=True),
    dict(alpha=0.3, eps=0.2),
)


def gang_faelle(anzahl, start_seed=2000):
    rng_l = (3, 5, 6, 8)
    for i in range(anzahl):
        kw = ANTRIEBE[i % len(ANTRIEBE)]
        yield ("gang", rng_l[i % 4], 0.0 if i % 3 else 0.1), start_seed + i, kw


@pytest.mark.parametrize("spec,seed,kw", list(gang_faelle(36)))
def test_eigener_lerner_und_kern_sind_im_gang_gleich(spec, seed, kw):
    a = eigener_lauf(spec, seed, 8000, **kw)
    b = bonus_lauf(spec, seed, 8000, **kw)
    assert (a["treffer"], a["geloest_nach"]) == (b["treffer"], b["geloest_nach"])


def test_im_lager_ist_die_politik_beim_gemeldeten_schritt_wirklich_gut():
    """Der Kern prüft im Lager in Abständen und mit einem Gleichungssystem. Hier: derselbe Weg mit eigenem Lerner bis zum
    gemeldeten Schritt, dann die Politik per Wertiteration (mindestens 95 % vom Bestwert)."""
    spec = ("lager", 2, 0.0, False, False)
    geprueft = 0
    for seed in range(2000, 2012):
        b = bonus_lauf(spec, seed, 100_000, 1.0, q0=1.0, beta=0.001)
        if b["geloest_nach"] is None:                              # einzelne Läufe lösen nicht (in der Messreihe 1 von 30)
            continue
        a = eigener_lauf(("lager", 2, 0.0), seed, b["geloest_nach"], 1.0, q0=1.0, beta=0.001)
        assert a["treffer"] == b["treffer"]
        assert _wert(a["welt"], a["P"], a["R"], a["maske"]) >= a["ziel"] - 1e-6, seed
        geprueft += 1
        if geprueft == 3:
            break
    assert geprueft == 3


def test_erster_besuch_gleich_dem_ersten_wert_des_lerners():
    for q0 in (0.0, 0.1, 1.0, 10.0, 100.0):
        for beta in (0.0, 0.001, 0.1, 3.0):
            erg = K.spur(q0, beta, L=12, seed=3000, budget=1)
            assert erg["werte"][0] == K.erster_besuch(q0, beta)[0], (q0, beta)
