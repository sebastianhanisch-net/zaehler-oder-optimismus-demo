"""Verdikte an gesetzten Werten: jeder Zweig, jede Zahl im Text."""

import math

import pytest

import zoo_core as K
import zoo_evaluation as E
import zoo_tabellen as T


def test_zahlformate():
    assert E.regler(0.001) == "0,001" and E.regler(10.0) == "10" and E.regler(0.0) == "0"
    assert E.wert(0.991) == "0,991" and E.wert(10.0) == "10" and E.wert(1.69999999) == "1,7"
    assert E.tausend(13364) == "13 364"
    assert E.schritte(math.inf) == "nie" and E.schritte(135.0) == "135" and E.schritte(73.5) == "73,5" and E.schritte(13364.5) == "13 364,5"
    assert E.mal(1.111) == "1,11-fach" and E.mal(92.4) == "92-fach"
    assert E.zellentext(math.inf, 30) == "nie (30)" and E.zellentext(135.0, 0) == "135" and E.zellentext(135.0, 4) == "135 (4)"
    assert E.balkentext(math.inf, 29) == "nie (29 von 30 ohne Lösung)" and E.balkentext(1258.0, 1) == "1 258 (1 von 30 ohne Lösung)"


@pytest.mark.parametrize("q0,beta,art,stueck", [
    (0.0, 0.0, "info", "den Wert **0**"),
    (0.0, 0.1, "warning", "(**0,1** gegen **0**)"),
    (1.0, 0.1, "warning", "(**1,09** gegen **1**)"),
    (1.0, 0.001, "success", "(**1** gegen **0,991**)"),
    (1.0, 0.01, "info", "genau auf der Grenze"),
    (100.0, 0.001, "success", "(**100** gegen **99,001**)"),
])
def test_erster_besuch(q0, beta, art, stueck):
    kind, text = E.verdict_erster_besuch(q0, beta)
    if (q0, beta) == (1.0, 0.01):
        assert kind == "info"
    else:
        assert kind == art
    assert stueck in text or (q0, beta) == (1.0, 0.01) and "gleich" in text


def _erg(geloest, treffer, felder=(1, 2, 3), budget=20_000):
    return {"geloest_nach": geloest, "treffer": treffer, "feld": list(felder), "budget": budget}


def test_lauf_geloest():
    kind, text = E.verdict_lauf(_erg(1500, 130), 1.0, 0.001)
    assert kind == "success" and "Schritt **130**" in text and "Schritt **1 500**" in text


def test_lauf_belohnung_gesehen_aber_nicht_geloest():
    kind, text = E.verdict_lauf(_erg(None, 130), 1.0, 1.0)
    assert kind == "warning" and "Schritt 130" in text and "20 000" in text


def test_lauf_ohne_belohnung_mit_und_ohne_satz_a():
    kind, text = E.verdict_lauf(_erg(None, None, (1, 2, 4, 1)), 0.0, 0.1)
    assert kind == "warning" and "Feld 4 von 12" in text and "Satz A" in text
    for q0, beta in ((1.0, 0.1), (0.0, 0.0)):
        assert "Satz A" not in E.verdict_lauf(_erg(None, None), q0, beta)[1]


def _zelle(median, nie):
    return {"median": median, "nie": nie, "cfg": {}}


def _nach(monkeypatch, opt, zahl, zeit, nie=(0, 0, 0)):
    werte = {k: _zelle(m, n) for k, m, n in zip(K.NACH_ANTRIEBE, (opt, zahl, zeit), nie)}
    monkeypatch.setattr(T, "nachmessung", lambda: {(a, k): werte[k] for a in K.AUFGABE_LISTE for k in werte})


def test_vergleich_nennt_jede_zahl(monkeypatch):
    werte = {"opt": _zelle(135.0, 0), "zahl": _zelle(121.0, 0), "zeit": _zelle(118.0, 0), "zahl0": _zelle(math.inf, 30), "eps": _zelle(15000.0, 0)}
    monkeypatch.setattr(T, "zelle", lambda a, k: werte[k])
    _nach(monkeypatch, 148.0, 119.0, 124.0)
    kind, text = E.verdict_vergleich("gang12")
    assert kind == "info"
    assert "30 von 30 Läufen lösen nie" in text
    assert "Median 121 statt 135 Schritte, 1,12-fach so schnell" in text
    assert "Median 118 gegen 121, praktisch gleich" in text
    assert "Läufe ohne Lösung" not in text and "Würfeln" not in text
    assert "Startwert allein 148, mit Zählbonus 119, mit Zeitbonus 124 Schritte." in text and "halten hier nicht" not in text


def test_vergleich_mit_ausfaellen_und_langsamer(monkeypatch):
    werte = {"opt": _zelle(1000.0, 3), "zahl": _zelle(2000.0, 1), "zeit": _zelle(1000.0, 0), "zahl0": _zelle(math.inf, 29), "eps": _zelle(500.0, 0)}
    monkeypatch.setattr(T, "zelle", lambda a, k: werte[k])
    _nach(monkeypatch, 1000.0, 1050.0, 1000.0, nie=(7, 6, 8))
    text = E.verdict_vergleich("lager2")[1]
    assert "29 von 30" in text
    assert "Median 2 000 statt 1 000 Schritte, 2,00-fach so langsam" in text
    assert "Median 1 000 statt 2 000 Schritte, 2,00-fach so schnell" in text
    assert "Würfeln** schneller als der Startwert allein (Median 500 gegen 1 000 Schritte)" in text
    assert f"Läufe ohne Lösung: {K.ANTRIEB_NAMEN['opt']} 3, {K.ANTRIEB_NAMEN['zahl']} 1." in text
    assert "(ohne Lösung 7, 6 und 8 von 300)" in text and "halten hier nicht" in text


def test_praktisch_gleich_unter_zehn_prozent():
    assert E._art(1000.0, 1099.0) == "gleich" and E._art(1000.0, 1101.0) == "schneller" and E._art(1101.0, 1000.0) == "gleich"
    assert E._art(1120.0, 1000.0) == "langsamer"


def test_nur_im_gang_mit_rutschen_halten_die_abstaende_nicht():
    assert [a for a in K.AUFGABE_LISTE if "halten hier nicht" in E.verdict_vergleich(a)[1]] == ["gang12p"]


def test_karte_zaehlt_die_zellen():
    for aufgabe in K.KARTEN:
        z = T.karten_zaehlung(aufgabe)
        kind, text = E.verdict_karte(aufgabe)
        assert kind == "info"
        assert f"in {z['unter_alle_geloest']} von {z['unter']} Zellen" in text
        assert f"{z['ueber_langsam']} von {z['ueber']} Zellen" in text
        unter = text.split("Unter der roten Linie")[1].split("Weit darüber")[0]
        assert ("höchstens" in unter) == (z["unter_max_faktor"] >= 1 or z["unter_max_nie"] > 0)
        assert ("kleiner als ohne Bonus" in unter) == (z["unter_max_faktor"] < 1)
