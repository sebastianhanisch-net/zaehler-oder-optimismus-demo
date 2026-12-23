"""Eigenschaften, die aus dem Verfahren folgen und unabhängig vom Zahlenwert gelten müssen."""

import numpy as np
import pytest

import ek_bonus
import ek_lerner
import ek_mess
import zoo_core as K
from ek_bonus import bonus_lauf
from ek_welt import STROM_TIE, gang
from rw_rng import uniform

SPECS = (("gang", 8, 0.0), ("gang", 8, 0.1), ("lager", 2, 0.0, False, False))


@pytest.mark.parametrize("spec", SPECS)
def test_ohne_bonus_ist_der_bonus_lerner_bitgleich_zum_kern(spec):
    for seed in (3000, 3001, 3002):
        a = bonus_lauf(spec, seed, 50_000, 0.5, q0=1.0)
        b = ek_mess.lauf("opt", dict(alpha=0.5, q0=1.0), spec, seed, 50_000)
        assert [a[k] for k in ("geloest", "treffer", "geloest_nach")] == [b[k] for k in ("geloest", "treffer", "geloest_nach")]
        c = bonus_lauf(spec, seed, 50_000, 0.5, eps=0.1)
        d = ek_mess.lauf("eps", dict(alpha=0.5, eps=0.1), spec, seed, 50_000)
        assert [c[k] for k in ("geloest", "treffer", "geloest_nach")] == [d[k] for k in ("geloest", "treffer", "geloest_nach")]


@pytest.mark.parametrize("q0", [0.0, 1.0, 10.0])
def test_ohne_belohnung_und_ohne_bonus_steigt_kein_wert_ueber_den_startwert(q0):
    erg = K.spur(q0, 0.0, L=12, seed=3001, budget=2000)
    bis = erg["treffer"] - 1 if erg["treffer"] else len(erg["werte"])
    assert max(erg["werte"][:bis]) <= q0


def test_die_spur_ist_derselbe_lauf_wie_der_bonus_lerner():
    for q0 in (0.0, 0.01, 1.0, 100.0):
        for beta in (0.0, 0.001, 0.1):
            a = K.spur(q0, beta)
            b = bonus_lauf(("gang", 12, 0.0), K.LIVE_SEED, K.LIVE_BUDGET, K.LIVE_ALPHA, q0=q0, beta=beta)
            assert (a["treffer"], a["geloest_nach"]) == (b["treffer"], b["geloest_nach"]), (q0, beta)
            assert len(a["feld"]) == b["schritte"] and min(a["feld"]) == 1 and max(a["feld"]) <= 12


@pytest.mark.parametrize("spec", [("gang", 8, 0.0), ("gang", 12, 0.1), ("lager", 2, 0.0, False, False)])
def test_erste_belohnung_haengt_nicht_am_startwert_wenn_er_eine_zweierpotenz_ist(spec):
    # Ohne Bonus sind alle Werte bei Startwerten 2^k exakt skaliert: derselbe Weg, dieselbe erste Belohnung.
    for seed in (3000, 3001, 3002):
        treffer = {bonus_lauf(spec, seed, 100_000, 0.5, q0=q)["treffer"] for q in (2.0 ** -10, 0.125, 1.0, 16.0, 128.0)}
        assert len(treffer) == 1


@pytest.mark.parametrize("q0", [0.1, 1.0, 3.0, 10.0, 100.0])
def test_die_probierte_aktion_liegt_genau_unter_der_grenze_unter_der_unprobierten(q0):
    for alpha in (1.0, 0.5, 0.1):                                   # die Grenze hängt nicht an der Lernrate
        for anteil in (0.0, 0.5, 0.9, 0.99, 1.01, 1.1, 2.0, 30.0):
            probiert, unprobiert = K.erster_besuch(q0, anteil * K.schwelle(q0), alpha)
            assert (probiert < unprobiert) == (anteil < 1), (q0, anteil, alpha)


def test_eingesperrt_laeuft_der_lerner_einen_festen_saegezahn():
    """Bonus in der Belohnung, Startwert 0: Die erste falsche erste Wahl im Feld k sperrt ein. Danach läuft der Lerner für immer
    die Felder 1 bis k ab (dort ist die erste Wahl richtig gewesen und wird wiederholt)."""
    gefangen = 0
    for seed in range(3000, 3040):
        richtig = gang(6, 0.0, seed).korrekt
        u = uniform(seed, STROM_TIE, 0, np.arange(6))
        falsch = [s for s in range(6) if int(u[s] * 2) != richtig[s]]
        erg = K.spur(0.0, 0.1, L=6, seed=seed, budget=200)
        if not falsch:
            assert erg["treffer"] == 6
            continue
        k = falsch[0] + 1
        gefangen += 1
        assert erg["treffer"] is None
        assert erg["feld"] == [(t % k) + 1 for t in range(200)], seed
    assert gefangen > 30


@pytest.mark.slow
@pytest.mark.parametrize("delta", [-1e-9, 1e-9])
def test_gelost_haengt_nicht_an_der_letzten_nachkommastelle_der_schwelle(monkeypatch, delta):
    """Im Lager wird die Politik mit einem Gleichungssystem ausgewertet. Kippte ein Lauf bei Schwelle 95 % +- 1e-9, könnte er auf
    anderer Hardware anders ausgehen."""
    spec = ("lager", 2, 0.0, False, False)
    normal = [bonus_lauf(spec, s, 100_000, 1.0, q0=1.0, beta=0.001)["geloest_nach"] for s in (3000, 3001, 3002, 3003)]
    for modul in (ek_bonus, ek_lerner):
        monkeypatch.setattr(modul, "SCHWELLE", 0.95 + delta)
    verschoben = [bonus_lauf(spec, s, 100_000, 1.0, q0=1.0, beta=0.001)["geloest_nach"] for s in (3000, 3001, 3002, 3003)]
    assert verschoben == normal
