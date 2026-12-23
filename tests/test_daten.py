"""Die vorgerechneten Dateien: vollständig, in sich stimmig, aus dem Messskript und mit dem Kern nachrechenbar."""

import pytest

import zoo_core as K
import zoo_tabellen as T
from ek_mess import MESS, TUNE_SICHER, median


def test_antriebe_sind_vollstaendig():
    final = {(a, k) for (a, k, v) in T.antriebe() if v == "final"}
    assert final == {(a, k) for a in K.AUFGABE_LISTE for k in K.ANTRIEBE}


def test_median_und_ausfaelle_folgen_aus_den_einzellaeufen():
    for z in T.antriebe().values():
        assert len(z["geloest_nach"]) == len(MESS) == 30
        assert z["median"] == median(z["geloest_nach"])
        assert z["nie"] == sum(v is None for v in z["geloest_nach"])
        assert 0 <= z["tune_nie"] <= len(TUNE_SICHER)
        _, budget = K.ANTRIEB_AUFGABEN[z["aufgabe"]]
        assert all(v is None or 0 < v <= budget for v in z["geloest_nach"])


def test_gewaehlte_einstellungen_stehen_im_raster_oder_in_dessen_erweiterung():
    for (aufgabe, antrieb, variante), z in T.antriebe().items():
        for name, wert in z["cfg"].items():
            erlaubt = {c[name] for c in K.BASIS_RASTER[antrieb]}
            if variante == "final":
                erlaubt |= set(K.FOLGE[name])
            assert wert in erlaubt, (aufgabe, antrieb, variante, name, wert)


def test_randmarkierung_stimmt_mit_der_gewaehlten_einstellung():
    for z in T.antriebe().values():
        for eintrag in filter(None, z["rand"].split(";")):
            name, wert = eintrag.split("=")
            assert z["cfg"][name] == float(wert)


def test_karte_ist_vollstaendig_und_stimmig():
    zellen = T.karte()
    assert set(zellen) == {(a, q, b) for a in K.KARTEN for q in K.KARTE_Q0 for b in K.KARTE_BETA}
    for (aufgabe, _, _), z in zellen.items():
        L, p, alpha = K.KARTEN[aufgabe]
        assert (int(z["L"]), float(z["p"]), float(z["alpha"])) == (L, p, alpha)
        assert z["median"] == median(z["geloest_nach"]) and z["nie"] == sum(v is None for v in z["geloest_nach"])


def test_saetze_datei_ist_vollstaendig():
    a = [z for z in T.saetze() if z["satz"] == "A"]
    b = [z for z in T.saetze() if z["satz"] == "B"]
    assert len(a) == 4 * 3 and len(b) == 6 * 2
    for z in a:
        assert int(z["abweichungen"]) == 0 and z["geloest"] == z["vorhergesagt"] and int(z["laeufe"]) == 4000
    for z in b:
        assert abs(float(z["mittel"]) - float(z["erwartet"])) < 3 * float(z["se"])
    for L in {z["L"] for z in b}:                                   # Lernrate und c ändern nichts vor der ersten Belohnung
        a1, a2 = [z for z in b if z["L"] == L]
        assert (a1["mittel"], a1["median"]) == (a2["mittel"], a2["median"])


def test_nachmessung_ist_vollstaendig_und_nutzt_die_gewaehlten_einstellungen():
    nach = T.nachmessung()
    assert set(nach) == {(a, k) for a in K.AUFGABE_LISTE for k in K.NACH_ANTRIEBE}
    assert not set(K.NACH_SEEDS) & (set(MESS) | set(TUNE_SICHER))
    for (aufgabe, antrieb), z in nach.items():
        assert len(z["geloest_nach"]) == len(K.NACH_SEEDS) == 300
        assert z["median"] == median(z["geloest_nach"]) and z["nie"] == sum(v is None for v in z["geloest_nach"])
        spec, budget = K.ANTRIEB_AUFGABEN[aufgabe]
        if aufgabe.startswith("gang"):                                # Stichprobe: erster Lauf jeder Gang-Zelle neu
            r = K.antriebslauf(antrieb, T.zelle(aufgabe, antrieb)["cfg"], spec, K.NACH_SEEDS[0], budget)
            assert r["geloest_nach"] == z["geloest_nach"][0], (aufgabe, antrieb)


# Nachrechnen ohne Gleichungssystem (Gang): exakt. Im Lager dieselben Schritte; der Schwellentest in test_eigenschaften.py zeigt,
# dass sie nicht an der letzten Nachkommastelle hängen.
@pytest.mark.parametrize("aufgabe,antrieb,seeds", [
    ("gang8", "opt", 4), ("gang12", "zahl", 3), ("gang12", "zeit", 3), ("gang12", "wahl", 3), ("gang12p", "opt", 3),
    ("gang12", "eps", 2), ("gang8", "wahl0", 2), ("gang12", "zahl0", 2), ("lager2", "opt", 2), ("lager2", "zahl", 2),
])
def test_stichprobe_der_messung_neu_gerechnet(aufgabe, antrieb, seeds):
    z = T.zelle(aufgabe, antrieb)
    spec, budget = K.ANTRIEB_AUFGABEN[aufgabe]
    for i in range(seeds):
        r = K.antriebslauf(antrieb, z["cfg"], spec, MESS[i], budget)
        assert r["geloest_nach"] == z["geloest_nach"][i], (aufgabe, antrieb, i)


@pytest.mark.parametrize("aufgabe,q0,beta", [("gang8", 0.0, 0.0), ("gang12", 1.0, 0.001), ("gang12", 0.1, 3.0), ("gang12p", 10.0, 0.1)])
def test_stichprobe_der_karte_neu_gerechnet(aufgabe, q0, beta):
    z = T.karte()[(aufgabe, q0, beta)]
    for i in range(3):
        assert K.karte_lauf(aufgabe, q0, beta, MESS[i])["geloest_nach"] == z["geloest_nach"][i]


def test_gemeinsame_zellen_haben_das_raster_der_reihe():
    """Die fünf Aufgaben, die auch andere Demos rechnen: Ohne Randerweiterung ist das Raster das gemeinsame (ek_raster)."""
    from ek_raster import AUFGABEN, RASTER
    for aufgabe in K.GEMEINSAME_AUFGABEN:
        assert K.ANTRIEB_AUFGABEN[aufgabe] == AUFGABEN[aufgabe]
    for antrieb in ("eps", "opt", "zahl", "zeit", "wahl"):
        assert K.BASIS_RASTER[antrieb] is RASTER[antrieb]


def test_erweiterung_am_rand():
    raster = [dict(alpha=a, beta=b) for a in (1.0, 0.5) for b in (0.1, 1.0)]
    assert K.am_rand(raster, dict(alpha=1.0, beta=0.1)) == [("beta", 0.1, "unten")]          # alpha = 1 ist natürliche Grenze
    neu, mehr = K.erweitern(raster, K.am_rand(raster, dict(alpha=0.5, beta=1.0)))
    assert mehr and {(c["alpha"], c["beta"]) for c in neu} == {(a, b) for a in (1.0, 0.5, 0.3) for b in (0.1, 1.0, 3.0)}
    assert neu[: len(raster)] == raster
    _, mehr = K.erweitern([dict(alpha=1.0, beta=0.0001), dict(alpha=1.0, beta=1.0)], [("beta", 0.0001, "unten")])
    assert not mehr                                                                             # Ende der Folge
