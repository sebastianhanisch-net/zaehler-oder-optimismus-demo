"""Konstanten: Regler-Stufen, Presets und Farben."""

APP_TITLE = "Woher kommt der Antrieb?"

# Die Stufen der beiden Regler sind zugleich die Zeilen und Spalten der Karte im zweiten Reiter.
Q0_STUFEN = (0.0, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0)
BETA_STUFEN = (0.0, 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0)

DEFAULT_Q0, DEFAULT_BETA = 0.0, 0.1

PRESETS = {
    "Bonus ohne Startwert": {"q0": 0.0, "beta": 0.1},
    "Kleiner Startwert, kleiner Bonus": {"q0": 1.0, "beta": 0.001},
    "Bonus zu groß": {"q0": 1.0, "beta": 0.1},
}
PRESET_HELP = {
    "Bonus ohne Startwert": "Startwert 0, Zählbonus 0,1: In jedem Feld wiederholt der Lerner seine erste Wahl und kommt nicht ans Ziel.",
    "Kleiner Startwert, kleiner Bonus": "Startwert 1, Zählbonus 0,001: Unprobiertes sieht besser aus, der Lerner probiert Neues.",
    "Bonus zu groß": "Startwert 1, Zählbonus 0,1: Schon die erste Probe sieht besser aus als das Unprobierte.",
}

DEFAULT_KARTE = "gang12"
DEFAULT_VERGLEICH = "gang12"

# Anzahl der Schritte, die das Bild des Laufs höchstens zeigt
BILD_SCHRITTE = 400

# Farben (auch für Rot-Grün-Sehschwäche unterscheidbar)
FARBE_PROBIERT = "#D55E00"
FARBE_UNPROBIERT = "#0072B2"
FARBE_ZIEL = "#009E73"
FARBE_GRAU = "#8c8c8c"
FARBE_ZEIT = "#CC79A7"
