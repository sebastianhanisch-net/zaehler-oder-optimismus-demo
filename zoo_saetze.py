"""Die zwei Sätze über den Gang (ohne Rutschen) als Vorhersagen: ein anderer Rechenweg als der Lerner.

Satz A: Bonus in der Belohnung, Startwert 0. Nach der ersten Wahl in einem Feld ist die probierte Aktion die einzige mit positivem
Wert und wird danach immer gewählt. Gelöst wird also genau dann, wenn alle L ersten Wahlen richtig sind, und zwar in Schritt L.

Satz B: Bonus nur bei der Wahl, Startwert 0, Unprobiertes zuerst. Zwei Besuche eines Felds probieren jede Aktion genau einmal;
daraus folgt E[erste Belohnung] = 2^L - 1 + L/2."""

from fractions import Fraction

import numpy as np

from ek_welt import STROM_TIE, gang
from rw_rng import uniform


def satz_a_vorhersage(L, seed):
    """Löst der Lerner nach Satz A? Nur aus der richtigen Aktion je Feld und den Zufallszahlen für den Gleichstand (Zufalls-Seed)."""
    richtig = gang(L, 0.0, seed).korrekt
    u = uniform(seed, STROM_TIE, 0, np.arange(L))
    return all(int(u[s] * 2) == richtig[s] for s in range(L))


def satz_b_formel(L):
    return Fraction(2 ** L - 1) + Fraction(L, 2)


def satz_b_exakt(L):
    """E[erste Belohnung] durch Aufzählung aller Münzen in Brüchen (kleine L). Zustand: Feld und offener Zug je Feld."""
    summe = [Fraction(0)]

    def besuch(s, offen, schritte, gewicht):
        if offen[s] is None:                                     # erster Besuch eines Paares: Münze
            for erst_richtig in (True, False):
                neu = list(offen)
                neu[s] = "falsch" if erst_richtig else "richtig"   # was im nächsten Besuch noch fehlt
                zug(s, neu, schritte, gewicht / 2, erst_richtig)
        else:
            richtig = offen[s] == "richtig"
            neu = list(offen)
            neu[s] = None
            zug(s, neu, schritte, gewicht, richtig)

    def zug(s, offen, schritte, gewicht, richtig):
        schritte += 1
        if richtig:
            if s == L - 1:
                summe[0] += gewicht * schritte
                return
            besuch(s + 1, offen, schritte, gewicht)
        else:
            besuch(0, offen, schritte, gewicht)

    besuch(0, [None] * L, 0, Fraction(1))
    return summe[0]
