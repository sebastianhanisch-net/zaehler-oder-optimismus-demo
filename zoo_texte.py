"""Alle längeren Texte der App. Zahlen, die aus Messungen stammen, werden aus den vorgerechneten Dateien gebildet (zoo_tabellen)."""

import math

import zoo_core as K
import zoo_evaluation as E
import zoo_tabellen as T

GH = "https://github.com/sebastianhanisch-net/"
SPARSE_DICHT = GH + "sparse-dicht-demo"
BANDIT = "https://github.com/sebastian-hanisch/bandit-demo"
WUERFELN = GH + "wuerfeln-reicht-nicht-demo"
RMAX = GH + "rmax-demo"
VORWISSEN = GH + "vorwissen-beim-erkunden-demo"
NEUGIER = GH + "neugier-flackerlicht-demo"
WAHL = GH + "erkunden-verfahrenswahl-demo"

INTRO = """
Ein Lerner, der nur selten belohnt wird, muss Neues ausprobieren. Eine naheliegende Idee ist ein **Zählbonus**: Wer eine Aktion selten probiert hat, bekommt etwas extra.
Addiert man den Bonus aber auf die **Belohnung** und beginnt bei null, bekommt ihn nur, was schon probiert ist. Diese Demo zeigt, woher der Antrieb zum Ausprobieren
wirklich kommt.

Weiter unten: der **🔬 Fachteil**, **🚧 Wo die Annahmen enden** und die **📐 Mathematische Formulierung**.
"""

SO_FUNKTIONIERT = """
* **Der Gang:** 12 Felder hintereinander (auch 8 oder 16), auf jedem zwei Aktionen. Je Feld ist eine richtig, welche, weiß der Lerner nicht. Falsch führt zurück an den Anfang.
  Hinter dem letzten Feld liegt die Belohnung, danach geht es am Anfang weiter. Es gibt nur diese eine Belohnung.
* **Das Lager:** 2 oder 3 Räume mit 5 × 5 Feldern, zwischen Nachbarräumen je eine Tür, vier Richtungen, ein Ziel.
* **Der Lerner** (Q-Learning) merkt sich zu jeder Aktion in jedem Feld einen Wert und nimmt die mit dem höchsten; bei Gleichstand würfelt er.
* **Die Antriebe:** **Startwert Q₀** (den Wert hat jede Aktion am Anfang), **Zählbonus** β/√N (N: wie oft die Aktion in diesem Feld gewählt wurde, die laufende Wahl mitgezählt; der Bonus wird zur
  Belohnung addiert), **Wahlbonus** c/√N (zählt nur beim Auswählen, Unprobiertes zuerst) und **ε** (mit dieser Wahrscheinlichkeit eine zufällige Aktion).
* **Gelöst** heißt: Die Politik ist gut (mindestens 95 % vom Bestwert), nachdem der Lerner die Belohnung einmal gesehen hat.
"""

REITER1_TEXT = """
Der Gang hat 12 Felder. Der Lerner war **einmal** in einem Feld und hat dort eine Aktion probiert, eine Belohnung gab es nicht. Welche der beiden Aktionen sieht jetzt besser aus?
"""


def formel_zeile(q0, beta):
    probiert, unprobiert = K.erster_besuch(q0, beta)
    return (f"Probiert: Q₀ + 1 · (β + 0,99 · Q₀ − Q₀) = {E.wert(probiert)}. Nicht probiert: Q₀ = {E.wert(unprobiert)}. "
            f"Die Grenze liegt bei β = Q₀/100 = {E.wert(K.schwelle(q0))}. (Lernrate 1; gilt, solange im nächsten Feld noch eine Aktion unprobiert ist.)")


def lauf_hinweis(laenge=K.LIVE_L, seed=K.LIVE_SEED, budget=K.LIVE_BUDGET, bild=400):
    return (f"Ein einzelner Lauf zum Anschauen, keine Messung: Gang mit {laenge} Feldern ohne Rutschen, Lernrate 1, Zufalls-Seed {seed}, höchstens "
            f"{E.tausend(budget)} Schritte. Das Bild zeigt die ersten {bild} Schritte.")


def karte_hinweis(aufgabe):
    L, p, alpha = K.KARTEN[aufgabe]
    rutschen = f"; in {round(100 * p)} % der Schritte wird die andere Aktion ausgeführt" if p else ""
    return (f"**Vorgerechnet**, nicht live. Gang mit {L} Feldern{rutschen}, Lernrate {E.regler(alpha)}, je Zelle 30 Läufe (Zufalls-Seeds 3000 bis 3029), höchstens "
            f"{E.tausend(K.KARTE_BUDGET)} Schritte. Zahl in der Zelle: Median der Schritte bis gelöst; in Klammern: Läufe ohne Lösung. Grau „nie“: mindestens "
            "die Hälfte der Läufe ohne Lösung. Rote Linie: β = Q₀/100, die Grenze für den ersten Besuch eines Felds.")


KARTE_VERGLEICHBAR = ("Diese Karte und der dritte Reiter lassen sich nicht vergleichen: Hier sind Lernrate und Budget fest vorgegeben, dort ist jeder Antrieb für sich "
                      "abgestimmt, und das Budget ist mindestens 100 000 Schritte.")


def vergleich_hinweis(aufgabe):
    _, budget = K.ANTRIEB_AUFGABEN[aufgabe]
    rutschen = " Mit Rutschen: In 10 % der Schritte wird eine andere Aktion ausgeführt." if aufgabe.endswith("p") else ""
    return (f"**Vorgerechnet**, nicht live. Jeder Antrieb ist für sich abgestimmt (Zufalls-Seeds 1100 bis 1129: zuerst die wenigsten Läufe ohne Lösung, dann der "
            f"kleinste Median) und auf 30 anderen Läufen gemessen (3000 bis 3029), höchstens {E.tausend(budget)} Schritte. Startwert, Zähl- und Zeitbonus sind "
            f"zur Probe auf 300 weiteren Läufen nachgemessen (5000 bis 5299). „Praktisch gleich“ heißt: weniger als 10 % Unterschied.{rutschen}")


def einstellung(cfg):
    """Die gewählte Einstellung in Worten."""
    teile = []
    if "alpha" in cfg:
        teile.append(f"Lernrate {E.regler(cfg['alpha'])}")
    for k, name in (("q0", "Q₀"), ("beta", "β"), ("cw", "c"), ("eps", "ε")):
        if k in cfg:
            teile.append(f"{name} = {E.regler(cfg[k])}")
    return ", ".join(teile)


def einstellungen_tabelle(aufgabe, antriebe):
    zeilen = ["| Antrieb | gewählte Einstellung | Median der Schritte | Läufe ohne Lösung (von 30) |", "|---|---|---|---|"]
    for k in antriebe:
        z = T.zelle(aufgabe, k)
        zeilen.append(f"| {K.ANTRIEB_NAMEN[k]} | {einstellung(z['cfg'])} | {E.schritte(z['median'])} | {z['nie']} |")
    return "\n".join(zeilen)


def _zellentext(aufgabe, antrieb):
    z = T.zelle(aufgabe, antrieb)
    return E.zellentext(z["median"], z["nie"]) if math.isfinite(z["median"]) else f"nie ({z['nie']})"


def gesamttabelle():
    """Alle Antriebe und Aufgaben (Median; Läufe ohne Lösung in Klammern)."""
    kopf = ["Antrieb"] + [K.AUFGABE_NAMEN[a] for a in K.AUFGABE_LISTE]
    zeilen = ["| " + " | ".join(kopf) + " |", "|" + "---|" * len(kopf)]
    for k in K.ANTRIEBE:
        zeilen.append("| " + " | ".join([K.ANTRIEB_NAMEN[k]] + [_zellentext(a, k) for a in K.AUFGABE_LISTE]) + " |")
    return "\n".join(zeilen)


def satz_a_tabelle():
    zeilen = ["| Felder L | Bonus β, Lernrate | gelöst von 4 000 | erwartet 2⁻ᴸ · 4 000 | Abweichungen von der Vorhersage |", "|---|---|---|---|---|"]
    for z in T.saetze():
        if z["satz"] == "A":
            soll = float(z["erwartet"])
            erwartet = E.tausend(soll) if soll == int(soll) else f"{soll:.1f}".replace(".", ",")
            zeilen.append(f"| {z['L']} | β = {E.regler(float(z['beta']))}, α = {E.regler(float(z['alpha']))} | {E.tausend(int(z['geloest']))} | "
                          f"{erwartet} | {z['abweichungen']} |")
    return "\n".join(zeilen)


def satz_b_tabelle():
    """Vor der ersten Belohnung sind alle Werte 0; Lernrate und c ändern die Wahl nicht. Darum eine Spalte (Lernrate 1, c = 0,1)."""
    zeilen = ["| Felder L | 2ᴸ − 1 + L/2 | gemessen: Mittel aus 2 000 Läufen ± Standardfehler |", "|---|---|---|"]
    for z in T.saetze():
        if z["satz"] == "B" and float(z["alpha"]) == 1.0:
            stellen = 2 if int(z["L"]) <= 4 else 1
            mittel = f"{float(z['mittel']):.{stellen}f} ± {float(z['se']):.{stellen}f}".replace(".", ",")
            zeilen.append(f"| {z['L']} | {E.tausend(float(z['erwartet']))} | {mittel} |")
    return "\n".join(zeilen)


FACHTEIL_SAETZE = """
**Satz A (Bonus in der Belohnung, Startwert 0, Gang ohne Rutschen).** Nach der ersten Wahl in einem Feld ist die probierte Aktion die einzige mit positivem Wert.
Danach wird nur noch sie gewählt. War sie falsch, wird die richtige nie probiert. Gelöst wird also genau dann, wenn alle L ersten Wahlen richtig sind
(Wahrscheinlichkeit 2⁻ᴸ), und zwar in Schritt L. Das hängt nicht an β und nicht an der Lernrate, und es gilt für jeden Bonus über null in der Belohnung,
auch für den Zeitbonus unten.

**Satz B (Bonus nur bei der Wahl, Startwert 0, Gang ohne Rutschen).** Unprobiertes kommt zuerst, dann die seltener gewählte Aktion. Zwei Besuche eines Felds probieren
daher jede Aktion genau einmal; bei gleich häufig gewählten entscheidet der Zufall. Solange noch keine Belohnung kam, folgt daraus: Die erste Belohnung kommt im Mittel
in Schritt 2ᴸ − 1 + L/2. Das ist etwa halb so lange wie beim reinen Würfeln, wächst aber weiter exponentiell mit der Länge.
"""

FACHTEIL_KONTROLLE = """
**Die Kontrolle: ein Bonus, der nicht zählt.** Der Zeitbonus β/√(t+1) (t: Schrittzahl) wird mit der Zeit kleiner, unterscheidet aber weder Felder noch Aktionen.
Ist er so gut wie der Zählbonus, dann braucht es für diesen Gewinn kein Zählen. Mit Startwert 0 sperrt er den Lerner genauso ein (Satz A).
"""


ZEICHEN = {"alpha": "Lernrate", "q0": "Q₀", "beta": "β", "cw": "c", "eps": "ε"}


def raster_text():
    rand = []
    for (aufgabe, antrieb, variante), z in T.antriebe().items():
        if variante == "final" and z["rand"] and z["tune_nie"] < 30:
            werte = ", ".join(f"{ZEICHEN[n]} = {E.regler(float(w))}" for n, w in (e.split("=") for e in z["rand"].split(";")))
            rand.append(f"{K.AUFGABE_NAMEN[aufgabe]}, {K.ANTRIEB_NAMEN[antrieb]}: {werte}")
    erweitert = sum(1 for (_, _, v) in T.antriebe() if v == "basis")
    text = (f"**Raster.** Liegt die beste Einstellung am Rand ihres Rasters, wird es erweitert und neu abgestimmt (Lernrate 1 und ε = 1 sind natürliche Grenzen). "
            f"In {erweitert} von {len(K.AUFGABE_LISTE) * len(K.ANTRIEBE)} Zellen wurde dabei eine andere Einstellung gewählt; die Zahlen ohne Erweiterung stehen "
            "in der Datei `zoo_antriebe.csv`. Beim Zählbonus ohne Startwert löste beim Abstimmen kein Lauf; dort gibt es nichts zu erweitern, denn die erste Wahl "
            "wird bei jedem β wiederholt.")
    if rand:
        text += " Am kleinsten Wert der Folge blieb die Wahl bei (der Bonus ist dort fast ausgeschaltet): " + "; ".join(rand) + "."
    return text


ABGRENZUNG = f"""
**Was das nicht ist.** Der Zählbonus hier ist modellfrei: Er zählt, wie oft eine Aktion gewählt wurde, und kennt kein Modell der Aufgabe. Er ist nicht MBIE-EB
(modellbasiert, siehe [R-Max]({RMAX})). Der Wahlbonus ähnelt UCB aus dem [Bandit-Problem]({BANDIT}) (dort zusätzlich mit ln t und ohne Folgefelder).
Wie stark der Startwert allein wirkt und wo er kippt, zeigt [Spärliche und dichte Belohnung]({SPARSE_DICHT}).
"""

LITERATUR = """
**Literatur** (in Teilen gelesen, die hier genutzten Stellen am Volltext):

* Koenig und Simmons (1996), *The Effect of Representation and Knowledge on Goal-Directed Exploration with Reinforcement-Learning Algorithms*, Machine Learning 22:
  Q-Learning mit Startwert 0 und Belohnung nur am Ziel läuft bis zum ersten Treffer wie ein Zufallslauf; mit Startwert 1 sind es höchstens polynomial viele Schritte
  (Welt ohne Zufall, Lernrate 1, Ziel von überall erreichbar).
* Strehl (2007), *Probably Approximately Correct (PAC) Exploration in Reinforcement Learning*, Dissertation, Rutgers: MBIE-EB, der Zählbonus in einem gelernten Modell
  (Algorithmus 3).
* Bellemare und Ko-Autoren (2016), *Unifying Count-Based Exploration and Intrinsic Motivation*: ein Zählbonus auf die Belohnung in großen Räumen,
  mit Pseudo-Zählern.
* Rashid und Ko-Autoren (2020), *Optimistic Exploration even with a Pessimistic Initialisation*: Ein Bonus auf die Belohnung wertet nur auf, was
  schon gewählt wurde; in ihrem Beispiel mit Startwert 0 wählt ein gieriger Lerner immer wieder dieselbe Aktion.

Die Sätze A und B sind eigene Rechnungen.
"""

GRENZEN = """
| Annahme | Was gilt, wenn sie nicht stimmt | Mehr dazu |
|---|---|---|
| Wenige Felder und Aktionen, jede mit eigener Zahl | In großen Räumen kann man nicht einzeln zählen, man braucht Näherungen. Nicht gemessen. | – |
| Kein Rutschen für die beiden Sätze | Die Sätze A und B gelten für den Gang ohne Rutschen. Mit Rutschen gibt es nur Messungen. | – |
| Erster Besuch mit unprobiertem Nachfolger | Die Grenze β = Q₀/100 gilt nur dann exakt, und sie hängt an γ = 0,99. | – |
| Diese Aufgaben, Bonusform und Raster | „Zählen bringt wenig“ ist kein allgemeines Gesetz. | – |
| Kein Verfahren mit Garantie | Über Verfahren mit eigener Lernrate und Konfidenzbonus oder MBIE-EB sagt diese Demo nichts. | [R-Max]({RMAX}) |
| Startwert frei wählbar | Wo er kippt, ist hier nicht untersucht. | [Spärliche und dichte Belohnung]({SPARSE}) |
""".replace("{RMAX}", RMAX).replace("{SPARSE}", SPARSE_DICHT)

MATHE = r"""
**Aufgabe.** Fortlaufender Entscheidungsprozess mit Abzinsung $\gamma = 0{,}99$, Zustände $s$ (Felder), Aktionen $a$, Belohnung $r = 1$ nur am Ziel; danach geht es am Start weiter.

**Lerner.** Nach jedem Schritt $(s, a, s', r)$ mit Lernrate $\alpha$:
$$Q(s,a) \leftarrow Q(s,a) + \alpha\,\big(r + b + \gamma \max_{a'} Q(s',a') - Q(s,a)\big),\qquad Q(s,a) = Q_0 \text{ am Anfang.}$$

**Bonus zur Belohnung.** Zählbonus $b = \beta/\sqrt{N(s,a)}$ ($N$ zählt den laufenden Besuch mit), Zeitbonus $b = \beta/\sqrt{t+1}$ (Kontrolle).

**Auswahl.** $\arg\max_a Q(s,a)$, bei Gleichstand gleichverteilt. Mit Wahlbonus $\arg\max_a \big(Q(s,a) + c/\sqrt{N(s,a)}\big)$, $N = 0$ zählt als unendlich. Mit $\varepsilon$ wird stattdessen zufällig gewählt.

**Gelöst.** Die gierige Politik (Gleichstand gleichverteilt) wird exakt ausgewertet und erreicht mindestens $0{,}95 \cdot V^*(s_0)$, und die Belohnung wurde schon gesehen. Im Lager wird nur alle $\max(10, t/100)$ Schritte geprüft ($t$: Schrittzahl).

**Erster Besuch mit $\alpha = 1$.** Probiert: $Q_0 + (\beta + \gamma Q_0 - Q_0) = \beta + \gamma Q_0$, unprobiert: $Q_0$. Das Unprobierte sieht besser aus, wenn $\beta < (1-\gamma)\,Q_0 = Q_0/100$.

**Satz B.** $\mathbb{E}[T] = 2^L - 1 + L/2$, $T$ der Schritt der ersten Belohnung.
"""

WEITER = (f"Mehr aus der Reihe „Erkunden bei seltener Belohnung“: [Würfeln reicht nicht]({WUERFELN}) zeigt, wie schnell die Aufgabe mit der Länge schwer wird, "
          f"[R-Max]({RMAX}) sucht gezielt das Unbekannte, [Suchen oder bleiben?]({VORWISSEN}) nutzt Vorwissen, [Neugier und das Flackerlicht]({NEUGIER}) zeigt, "
          f"wo Neugier auf Vorhersagefehler hängen bleibt, und [die Verfahrenswahl]({WAHL}) stellt die Verfahren nebeneinander.")
