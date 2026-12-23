"""Die Mini-Instanz von Hand (Gang mit 2 Feldern, Lernrate 1, Abzinsung 0,99). Die erste Zufallszahl 0,7 wählt Aktion 1 (falsch),
die weiteren 0,2 wählen bei Gleichstand Aktion 0 (richtig)."""

import math

import zoo_core as K

FALSCH_DANN_RICHTIG = [0.7] + [0.2] * 9


def test_a_bonus_in_der_belohnung_ohne_startwert_findet_nichts(hand):
    r = hand(FALSCH_DANN_RICHTIG, 1000, beta=1.0)
    # Schritt 1: Q(Feld 1, falsch) = 1 + 0,99 * 0 = 1. Danach ist die falsche Aktion die einzige über 0 und wird immer gewählt.
    assert r["treffer"] is None and r["geloest_nach"] is None


def test_a_wert_nach_zwei_schritten_von_hand():
    q1 = 1.0 + 0.99 * 0.0                                     # erster Schritt: r = beta / sqrt(1), alle Werte 0
    q2 = 1 / math.sqrt(2) + 0.99 * q1                         # zweiter Schritt: dieselbe Aktion, N = 2, max Q(Feld 1) = q1
    assert math.isclose(q2, 1.697106781186547, rel_tol=1e-12)
    erg = K.spur(0.0, 1.0, L=2, seed=3000, budget=2)          # nur die Rechnung nachsehen, nicht die Richtung
    assert math.isclose(erg["werte"][0], 1.0, rel_tol=1e-12)


def test_b_startwert_eins_findet_die_belohnung_im_dritten_schritt(hand):
    # Schritt 1: falsch, Q(1,falsch) = 0,99 < 1, also ist jetzt die unprobierte Aktion besser; Schritt 2 richtig, Schritt 3 Belohnung
    r = hand(FALSCH_DANN_RICHTIG, 100, q0=1.0)
    assert r["treffer"] == 3 and r["geloest_nach"] is not None


def test_c_wahlbonus_ohne_startwert_belohnung_im_dritten_geloest_im_vierten_schritt(hand):
    r = hand(FALSCH_DANN_RICHTIG, 100, cw=1.0)
    assert r["treffer"] == 3 and r["geloest_nach"] == 4


def test_d_schwelle_von_hand_und_wirkung(hand):
    # Q(probiert) = 1 + 1 * (beta + 0,99 * 1 - 1) = beta + 0,99: unter 1 bei beta = 0,005, über 1 bei beta = 0,02
    assert math.isclose(K.erster_besuch(1.0, 0.005)[0], 0.995, rel_tol=1e-12)
    assert math.isclose(K.erster_besuch(1.0, 0.02)[0], 1.01, rel_tol=1e-12)
    assert hand(FALSCH_DANN_RICHTIG, 100, q0=1.0, beta=0.005)["treffer"] == 3


def test_d_ueber_der_grenze_wird_die_falsche_aktion_nur_vorueber_wiederholt(hand):
    # Die falsche Aktion führt zum Anfang zurück: Q = beta / sqrt(N) + 0,99 * max(Q, 1). Erst beim zehnten Versuch fällt Q unter 1.
    q, unter_eins = 1.0, []
    for n in range(1, 11):
        q = 0.02 / math.sqrt(n) + 0.99 * max(q, 1.0)
        unter_eins.append(q < 1.0)
    assert unter_eins == [False] * 9 + [True]
    assert hand(FALSCH_DANN_RICHTIG, 11, q0=1.0, beta=0.02)["treffer"] is None
    r = hand(FALSCH_DANN_RICHTIG, 1000, q0=1.0, beta=0.02)
    assert r["treffer"] == 12 and r["geloest_nach"] == 12
