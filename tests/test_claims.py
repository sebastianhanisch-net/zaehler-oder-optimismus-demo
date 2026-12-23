"""Jede Zahl der README (und die zentralen Aussagen der App) gegen die vorgerechneten Dateien, über alle gezählten Zellen."""

import math
import re
from pathlib import Path

import pytest

import zoo_core as K
import zoo_evaluation as E
import zoo_tabellen as T
import zoo_texte as X

README = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
AUF = K.AUFGABE_LISTE
SPALTEN = ("eps", "opt", "zahl", "zeit", "zahl0", "wahl0")


def _m(a, k):
    return T.zelle(a, k)["median"]


def _n(a, k):
    """Median derselben Einstellung auf den 300 weiteren Läufen."""
    return T.nachmessung()[(a, k)]["median"]


def _quote(a, oben, unten):
    return _m(a, oben) / _m(a, unten)


def _absatz(anfang):
    return next(z for z in README.splitlines() if z.startswith(anfang))


@pytest.mark.parametrize("aufgabe", AUF)
def test_tabelle_der_antriebe(aufgabe):
    zeile = _absatz(f"| {K.AUFGABE_NAMEN[aufgabe]} |")
    zellen = [c.strip() for c in zeile.strip("|").split("|")][1:]
    assert zellen == [E.zellentext(_m(aufgabe, k), T.zelle(aufgabe, k)["nie"]) for k in SPALTEN]


def test_kernaussage():
    text = _absatz("**Kernaussage:**")
    assert f"{max(_quote(a, 'opt', 'zahl') for a in AUF):.2f}".replace(".", ",") == "1,29" and "höchstens das 1,29-Fache" in text
    assert max(_n(a, "opt") / _n(a, "zahl") for a in AUF) <= 1.29                    # auch auf den 300 weiteren Läufen
    karte = max(1 / (1 - g) for a in K.KARTEN for g in T.bester_gewinn_durch_bonus(a).values())
    assert 1.55 < karte < 1.6 and "bis knapp 1,6-fach" in text
    assert (_m("gang12p", "zahl"), _m("gang12p", "opt"), _n("gang12p", "zahl"), _n("gang12p", "opt")) == (335.0, 253.5, 330.5, 311.5)
    for zahl in ("335 gegen 253,5", "330,5 gegen 311,5", "brachte er nichts"):
        assert zahl in text
    assert all(T.zelle(a, "zahl0")["nie"] >= 29 for a in AUF)


@pytest.mark.parametrize("aufgabe", AUF)
def test_tabelle_der_nachmessung(aufgabe):
    ab = README.split("| Nachmessung |")[1]
    zeile = next(z for z in ab.splitlines() if z.startswith(f"| {K.AUFGABE_NAMEN[aufgabe]} |"))
    zellen = [c.strip() for c in zeile.strip("|").split("|")][1:]
    nach = [T.nachmessung()[(aufgabe, k)] for k in K.NACH_ANTRIEBE]
    assert zellen == [E.zellentext(n["median"], n["nie"]) for n in nach]


def test_budgets_und_seeds():
    text = _absatz("**Messung der Antriebe:**")
    assert "1100 bis 1129" in text and "3000 bis 3029" in text and "soweit die Wertefolge reicht" in text
    budgets = {a: K.ANTRIEB_AUFGABEN[a][1] for a in AUF}
    assert budgets == {a: (200_000 if a in ("gang12", "gang12p") else 400_000 if a == "gang16" else 100_000) for a in AUF}
    assert "100 000 Schritte, Gang mit 12 Feldern 200 000, mit 16 Feldern 400 000" in text
    assert list(K.NACH_SEEDS) == list(range(5000, 5300)) and "(Zufalls-Seeds 5000 bis 5299)" in _absatz("**Nachmessung:**")


def test_zaehlbonus_ohne_startwert():
    nie = [T.zelle(a, "zahl0")["nie"] for a in AUF]
    assert (min(nie), max(nie)) == (29, 30) and "29 bis 30 von 30 Läufen nie" in README
    assert all(math.isinf(_m(a, "zahl0")) for a in AUF)


def test_zaehlbonus_zum_startwert():
    q = {a: _quote(a, "opt", "zahl") for a in AUF}
    besser = ("gang8", "gang12", "gang16", "lager2")
    assert (round(min(q[a] for a in besser), 2), round(max(q[a] for a in besser), 2)) == (1.12, 1.29)
    n = {a: _n(a, "opt") / _n(a, "zahl") for a in AUF}
    assert (round(min(n[a] for a in besser), 2), round(max(n[a] for a in besser), 2)) == (1.16, 1.28)
    assert all(abs(x[a] - 1) < 0.05 for a in ("lager3", "lager2p") for x in (q, n))
    assert q["gang12p"] < 1 and n["gang12p"] < 1                                     # im Gang mit Rutschen nicht schneller
    assert set(besser) | {"lager3", "lager2p", "gang12p"} == set(AUF)
    zeile = _absatz("| Bringt der Zählbonus")
    assert "1,12- bis 1,29-mal" in zeile and "1,16- bis 1,28-mal" in zeile and "nicht schneller" in zeile


def test_zeitbonus_gegen_zaehlbonus():
    q = {a: _quote(a, "zeit", "zahl") for a in AUF}
    n = {a: _n(a, "zeit") / _n(a, "zahl") for a in AUF}
    assert max(q.values()) < 1.056 and max(n.values()) < 1.056                       # höchstens rund 5 % mehr, beide Male
    assert (round(100 * (1 - q["lager3"])), round(100 * (1 - n["lager3"]))) == (24, 23)
    assert all(18 < 100 * (1 - q[a]) < 21 for a in ("gang12p", "lager2p"))
    assert (round(100 * (1 - n["gang12p"])), round(100 * (1 - n["lager2p"]))) == (6, 10)
    assert (round(100 * (q["lager2"] - 1)), round(100 * (n["lager2"] - 1))) == (5, 1)
    zeile = _absatz("| Kommt dieser Gewinn vom Zählen?")
    for stueck in ("höchstens rund 5 %", "24 % weniger", "23 %", "rund 20 % weniger", "nur 6 und 10 %", "(5 % Unterschied, auf weiteren Läufen 1 %)"):
        assert stueck in zeile


def test_zaehlbonus_mit_epsilon():
    w = {a: _quote(a, "eps", "zahleps") for a in AUF}
    assert round(w["gang12"], 1) == 6.6 and round(w["gang16"]) == 39
    lager = ("lager2", "lager2p", "lager3")
    assert all(T.zelle(a, "zahleps")["cfg"]["eps"] == 1.0 for a in lager)            # der Weg ist dort reines Würfeln
    assert (round(1 / min(w[a] for a in lager), 2), round(max(w[a] for a in lager), 2)) == (1.27, 1.35)
    z = [_quote(a, "zeiteps", "zahleps") for a in AUF]
    assert (round(min(z), 2), round(max(z), 2)) == (0.88, 1.72) and max(z) == _quote("gang16", "zeiteps", "zahleps")
    for stueck in ("6,6-mal so schnell", "39-mal", "ε = 1", "1,27-mal langsamer bis 1,35-mal so schnell", "0,88- bis 1,72-mal"):
        assert stueck in _absatz("| Wie wirkt ein Zählbonus mit ε")


def test_wahlbonus_ohne_startwert():
    assert all(T.zelle(a, "wahl0")["nie"] == 0 for a in AUF)
    q = {a: _quote(a, "wahl0", "opt") for a in AUF}
    assert (round(q["gang8"]), round(q["gang12"]), round(q["gang16"])) == (10, 92, 782)
    assert (round(q["lager2"], 1), round(q["lager3"], 1)) == (2.1, 2.3)
    assert round(1 / q["lager2p"], 1) == 5.5
    kaum = [_quote(a, "eps", "wahl0") for a in ("gang8", "gang12", "gang16")]
    assert (round(min(kaum), 2), round(max(kaum), 2)) == (0.97, 1.34) and "0,97- bis 1,34-mal" in README


def test_rutschen_im_lager():
    assert (_m("lager2p", "opt"), _m("lager2p", "eps"), _m("lager2p", "wahl")) == (18596.5, 3514.5, 2167.5)
    assert (_m("lager2", "opt"), _m("gang12p", "opt"), _m("gang12", "opt")) == (1621.0, 253.5, 135.0)
    for zahl in ("18 596,5 statt 1 621", "253,5 statt 135", "3 514,5", "2 167,5"):
        assert zahl in _absatz("| Kostet Rutschen")


def test_karte():
    z = {a: T.karten_zaehlung(a) for a in K.KARTEN}
    for a in ("gang8", "gang12"):                                    # nur Zellen mit Bonus, ohne die Vergleichszellen
        assert z[a]["unter"] == z[a]["unter_alle_geloest"] == 36 and z[a]["unter_max_faktor"] < 1.0
    p = z["gang12p"]
    assert (p["unter"], p["unter_alle_geloest"], p["unter_max_nie"], round(p["unter_max_faktor"], 2)) == (36, 32, 4, 1.19)
    assert tuple(z[a]["ueber_langsam"] for a in ("gang8", "gang12", "gang12p")) == (44, 40, 36)
    text = _absatz("**Die Karte")
    assert "alle 36 Zellen mit Bonus" in text and "32 von 36" in text and "höchstens 4 Läufe" in text and "höchstens 1,19-mal so groß" in text
    assert "trennt nicht gelöst von ungelöst" in text
    assert "44 (8 Felder), 40 (12) und 36 (mit Rutschen) von 45" in text


def test_satz_a_zahlen():
    je = {}
    for z in T.saetze():
        if z["satz"] == "A":
            je.setdefault(int(z["L"]), set()).add((int(z["geloest"]), int(z["abweichungen"])))
    assert je == {2: {(967, 0)}, 4: {(253, 0)}, 6: {(68, 0)}, 8: {(14, 0)}}
    assert "967, 253, 68 und 14" in README and "1 000, 250, 62,5 und 15,6" in README


def test_satz_b_gegen_reines_wuerfeln():
    """Reines Würfeln braucht im Gang im Mittel 2^(L+1) - 2 Schritte bis zur ersten Belohnung; Satz B liegt für L = 12 bei der Hälfte."""
    erwartet = 0
    for L in range(1, 13):
        erwartet = 2 * (erwartet + 1)                   # ein weiteres Feld: erst so weit kommen, dann mit Wahrscheinlichkeit 1/2 richtig
        assert erwartet == 2 ** (L + 1) - 2
    assert abs((2 ** 12 - 1 + 6) / erwartet - 0.5) < 0.01
    assert "halb so lange wie beim reinen Würfeln" in X.FACHTEIL_SAETZE


def test_satz_b_abweichung():
    b = [z for z in T.saetze() if z["satz"] == "B"]
    assert max(abs(float(z["mittel"]) - float(z["erwartet"])) / float(z["se"]) for z in b) < 1.1
    assert "für L = 2, 4, …, 12, Abweichung je unter 1,1 Standardfehlern" in README
    assert sorted({int(z["L"]) for z in b}) == [2, 4, 6, 8, 10, 12]


def test_beispiel_von_hand_in_der_readme():
    assert math.isclose(1 / math.sqrt(2) + 0.99, 1.697106781186547)
    for zahl in ("1,697", "0,99", "0,995", "1,01", "Schritt 12", "nach zehn Fehlversuchen"):
        assert zahl in README
    assert "sperrt ein" not in README


def test_keine_offenen_platzhalter():
    assert not re.search(r"@@|TODO", README)


def test_app_verdikte_passen_zur_readme():
    """Der Text auf der Seite sagt für jede Aufgabe dasselbe Verhältnis wie die Zahlen."""
    for a in AUF:
        text = E.verdict_vergleich(a)[1]
        assert f"{T.zelle(a, 'zahl0')['nie']} von 30 Läufen lösen nie" in text
        assert ("Würfeln** schneller" in text) == (_m(a, "eps") < _m(a, "opt"))
    assert "höchstens" not in X.INTRO
