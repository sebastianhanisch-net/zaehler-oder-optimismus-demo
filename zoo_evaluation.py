"""Zahlformate und Verdikte der App als reine Funktionen (die App ruft st.<Art>(Text)); geprüft in tests/test_verdicts.py."""

import math

import zoo_core as K
import zoo_tabellen as T


# ---------------------------------------------------------------------------------------------------------------- Zahlformate

def regler(v):
    """Reglerwert ohne überflüssige Nullen, mit Dezimalkomma: 0,001; 10."""
    return f"{v:g}".replace(".", ",")


def wert(x):
    """Wert einer Aktion, bis zu vier Nachkommastellen, mit Dezimalkomma."""
    text = f"{x:.4f}".rstrip("0").rstrip(".")
    return ("0" if text == "-0" else text).replace(".", ",")


def tausend(n):
    return f"{int(n):,}".replace(",", " ")


def schritte(x):
    """Median in Schritten: „nie“, ganze Zahl mit Tausenderlücke oder eine Nachkommastelle."""
    if math.isinf(x):
        return "nie"
    if x == int(x):
        return tausend(x)
    return f"{x:,.1f}".replace(",", " ").replace(".", ",")


def mal(x):
    """Faktor mit zwei Nachkommastellen unter 10, sonst gerundet: 1,11-fach, 92-fach."""
    return (f"{x:.2f}" if x < 10 else f"{x:.0f}").replace(".", ",") + "-fach"


def zellentext(median, nie):
    """Text in einer Zelle der Karte."""
    if math.isinf(median):
        return f"nie ({nie})"
    if nie:
        return f"{schritte(median)} ({nie})"
    return schritte(median)


def balkentext(median, nie):
    if math.isinf(median):
        return f"nie ({nie} von 30 ohne Lösung)"
    if nie:
        return f"{schritte(median)} ({nie} von 30 ohne Lösung)"
    return schritte(median)


# ---------------------------------------------------------------------------------------------------------------- Verdikte, Reiter 1

GRENZE_RUNDUNG = 1e-9


def verdict_erster_besuch(q0, beta):
    """(Art, Text) für die zwei Balken nach dem ersten Versuch."""
    probiert, unprobiert = K.erster_besuch(q0, beta)
    if probiert == unprobiert:
        return "info", f"Beide Aktionen haben den Wert **{wert(probiert)}**: Sie stehen gleichauf, der Zufall entscheidet."
    if abs(probiert - unprobiert) < GRENZE_RUNDUNG:
        return "info", ("Hier liegt β genau auf der Grenze Q₀/100: Beide Werte sind bis auf die Rundung gleich, und welche Aktion der Lerner nimmt, "
                        "entscheidet die letzte Nachkommastelle.")
    if probiert > unprobiert:
        return "warning", (f"Nach **einem** Versuch sieht die probierte Aktion besser aus als die unprobierte (**{wert(probiert)}** gegen "
                           f"**{wert(unprobiert)}**). Beim nächsten Besuch dieses Felds nimmt der Lerner sie wieder.")
    return "success", (f"Das Unprobierte sieht jetzt besser aus als das gerade Probierte (**{wert(unprobiert)}** gegen **{wert(probiert)}**). "
                       "Beim nächsten Besuch dieses Felds probiert der Lerner eine andere Aktion.")


def verdict_lauf(erg, q0, beta, laenge=K.LIVE_L):
    """(Art, Text) für den Lauf im Gang."""
    geloest, treffer = erg["geloest_nach"], erg["treffer"]
    if geloest is not None:
        return "success", f"Die erste Belohnung kam in Schritt **{tausend(treffer)}**, gelöst war der Gang in Schritt **{tausend(geloest)}**."
    if treffer is not None:
        return "warning", (f"Die Belohnung kam zum ersten Mal in Schritt {tausend(treffer)}, gelöst war der Gang aber bis Schritt "
                           f"{tausend(erg['budget'])} nicht.")
    hoechstes = max(erg["feld"])
    text = (f"In {tausend(erg['budget'])} Schritten **keine** Belohnung. Weiter als Feld {hoechstes} von {laenge} kam der Lerner nie.")
    if q0 == 0 and beta > 0:
        text += " Bei Startwert 0 bleibt das so: Die erste Wahl in jedem Feld wird für immer wiederholt (Satz A im Fachteil)."
    return "warning", text


# ---------------------------------------------------------------------------------------------------------------- Verdikte, Reiter 2 und 3

def verdict_karte(aufgabe):
    z = T.karten_zaehlung(aufgabe)
    ohne = (f"{z['ohne_start_nie_min']}" if z["ohne_start_nie_min"] == z["ohne_start_nie_max"]
            else f"{z['ohne_start_nie_min']} bis {z['ohne_start_nie_max']}")
    median = ("der Median ist in jeder Zelle kleiner als ohne Bonus" if z["unter_max_faktor"] < 1.0
              else f"der Median ist höchstens {mal(z['unter_max_faktor']).replace('-fach', '-mal')} so groß wie ohne Bonus")
    unter = (f"in {z['unter_alle_geloest']} von {z['unter']} Zellen mit Bonus lösen alle 30 Läufe"
             + (f" (in den übrigen fehlen höchstens {z['unter_max_nie']})" if z["unter_max_nie"] else ""))
    return "info", (
        f"**Ohne Startwert** (unterste Zeile): Mit jedem Bonus über null lösen {ohne} von 30 Läufen nie. "
        f"**Unter der roten Linie** (β kleiner als Q₀/100): {unter}, und {median}. "
        f"**Weit darüber** (β mindestens dreimal Q₀/100): {z['ueber_langsam']} von {z['ueber']} Zellen brauchen im Median mindestens dreimal so viele Schritte "
        f"wie ohne Bonus oder lösen in mindestens der Hälfte der Läufe gar nicht.")


GLEICH_BIS = 0.10                                   # weniger als 10 % Unterschied heißt „praktisch gleich“


def _art(neu, alt):
    """"schneller", "gleich" oder "langsamer" (Median-Schritte, beide endlich)."""
    quote = alt / neu
    if abs(quote - 1) < GLEICH_BIS:
        return "gleich"
    return "schneller" if quote > 1 else "langsamer"


def _nachmessung_text(aufgabe):
    """Die Probe auf 300 weiteren Läufen; mit Hinweis, wenn sie anders ausgeht als die 30 Messläufe."""
    nach = {k: T.nachmessung()[(aufgabe, k)] for k in K.NACH_ANTRIEBE}
    text = (f" **Probe auf 300 weiteren Läufen** (gleiche Einstellungen, Median): Startwert allein {schritte(nach['opt']['median'])}, mit Zählbonus "
            f"{schritte(nach['zahl']['median'])}, mit Zeitbonus {schritte(nach['zeit']['median'])} Schritte")
    if any(n["nie"] for n in nach.values()):
        text += f" (ohne Lösung {nach['opt']['nie']}, {nach['zahl']['nie']} und {nach['zeit']['nie']} von 300)"
    text += "."
    for neu, alt in (("zahl", "opt"), ("zeit", "zahl")):
        if _art(T.zelle(aufgabe, neu)["median"], T.zelle(aufgabe, alt)["median"]) != _art(nach[neu]["median"], nach[alt]["median"]):
            return text + " Die Abstände der 30 Läufe halten hier nicht."
    return text


def _vergleich(neu, alt):
    """Satzteil: wie sich `neu` zu `alt` verhält (Median-Schritte)."""
    if math.isinf(neu) and math.isinf(alt):
        return "beide lösen in mindestens der Hälfte der Läufe nie"
    if math.isinf(neu):
        return "er löst in mindestens der Hälfte der Läufe nie"
    if math.isinf(alt):
        return f"Median {schritte(neu)} statt nie"
    art, quote = _art(neu, alt), alt / neu
    if art == "gleich":
        return f"Median {schritte(neu)} gegen {schritte(alt)}, praktisch gleich"
    if art == "schneller":
        return f"Median {schritte(neu)} statt {schritte(alt)} Schritte, {mal(quote)} so schnell"
    return f"Median {schritte(neu)} statt {schritte(alt)} Schritte, {mal(1 / quote)} so langsam"


def verdict_vergleich(aufgabe):
    opt, zahl, zeit, null = (T.zelle(aufgabe, k) for k in ("opt", "zahl", "zeit", "zahl0"))
    text = (f"**Zählbonus ohne Startwert:** {null['nie']} von 30 Läufen lösen nie. "
            f"In den 30 Messläufen: **Zählbonus zum Startwert dazu**, verglichen mit dem Startwert allein: {_vergleich(zahl['median'], opt['median'])}. "
            f"**Zeitbonus statt Zählbonus** (er zählt nicht, er wird nur mit der Zeit kleiner): {_vergleich(zeit['median'], zahl['median'])}.")
    wuerfeln = T.zelle(aufgabe, "eps")
    if wuerfeln["median"] < opt["median"]:
        text += (f" Hier ist reines **Würfeln** schneller als der Startwert allein (Median {schritte(wuerfeln['median'])} "
                 f"gegen {schritte(opt['median'])} Schritte).")
    nie = [f"{K.ANTRIEB_NAMEN[k]} {T.zelle(aufgabe, k)['nie']}" for k in ("opt", "zahl", "zeit") if T.zelle(aufgabe, k)["nie"]]
    if nie:
        text += " Läufe ohne Lösung: " + ", ".join(nie) + "."
    text += _nachmessung_text(aufgabe)
    return "info", text
