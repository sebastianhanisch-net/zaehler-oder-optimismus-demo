"""Die langen Texte: vollständig, ohne Platzhalter, Tabellen mit den richtigen Zeilen, Zahlen aus den Daten."""

import re

import zoo_core as K
import zoo_tabellen as T
import zoo_texte as X


def _texte():
    for name in dir(X):
        wert = getattr(X, name)
        if isinstance(wert, str) and name.isupper():
            yield name, wert
    yield "gesamt", X.gesamttabelle()
    yield "a", X.satz_a_tabelle()
    yield "b", X.satz_b_tabelle()
    yield "raster", X.raster_text()
    for a in K.AUFGABE_LISTE:
        yield a, X.einstellungen_tabelle(a, K.ANTRIEBE)
        yield f"hinweis {a}", X.vergleich_hinweis(a)
    for k in K.KARTEN:
        yield f"karte {k}", X.karte_hinweis(k)


def test_keine_platzhalter_und_keine_planwoerter():
    for name, text in _texte():
        for wort in ("TODO", "Vormessung", "Stück", "Phase 0", "{RMAX}", "{SPARSE}", "Saatwert", "Mutation"):
            assert wort not in text, (name, wort)
        assert not re.search(r"\b\d+\.\d+\b", text.replace("https", "")), (name, "Dezimalpunkt statt Komma")


def test_tabellen_haben_jede_zeile():
    gesamt = X.gesamttabelle().splitlines()
    assert len(gesamt) == 2 + len(K.ANTRIEBE) and gesamt[0].count("|") == len(K.AUFGABE_LISTE) + 2
    for a in K.AUFGABE_LISTE:
        assert len(X.einstellungen_tabelle(a, K.ANTRIEBE_HAUPT).splitlines()) == 2 + len(K.ANTRIEBE_HAUPT)
    assert len(X.satz_a_tabelle().splitlines()) == 2 + 12
    assert len(X.satz_b_tabelle().splitlines()) == 2 + 6


def test_einstellung_in_worten():
    assert X.einstellung(dict(alpha=1.0, q0=1.0, beta=0.001)) == "Lernrate 1, Q₀ = 1, β = 0,001"
    assert X.einstellung(dict(alpha=0.5, cw=10.0, eps=0.3)) == "Lernrate 0,5, c = 10, ε = 0,3"


def test_raster_text_nennt_die_erweiterten_zellen():
    erweitert = sum(1 for (_, _, v) in T.antriebe() if v == "basis")
    assert f"In {erweitert} von {len(K.AUFGABE_LISTE) * len(K.ANTRIEBE)} Zellen" in X.raster_text()


def test_formelzeile_nennt_beide_werte_und_die_grenze():
    text = X.formel_zeile(1.0, 0.001)
    assert "0,991" in text and "Q₀ = 1." in text and "β = Q₀/100 = 0,01" in text
