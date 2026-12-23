# Woher kommt der Antrieb? Zählbonus, Startwert und seltene Belohnung

Ein Lerner, der nur selten belohnt wird, muss Neues ausprobieren. Ein Bonus für selten Probiertes klingt nach Neugier. Addiert man ihn aber auf die Belohnung und beginnt bei null, bekommt ihn nur, was schon probiert ist. Woher kommt dann der Antrieb, etwas Neues zu versuchen?

**[→ Demo live ausprobieren](https://sebastianhanisch-zaehler-oder-optimismus-demo.streamlit.app/)** · [GitHub](https://github.com/sebastianhanisch-net/zaehler-oder-optimismus-demo)

Teil der Reihe „Erkunden bei seltener Belohnung“: [Würfeln reicht nicht](https://github.com/sebastianhanisch-net/wuerfeln-reicht-nicht-demo), **[Woher kommt der Antrieb?](https://github.com/sebastianhanisch-net/zaehler-oder-optimismus-demo)** (diese Demo), [R-Max](https://github.com/sebastianhanisch-net/rmax-demo), [Suchen oder bleiben?](https://github.com/sebastianhanisch-net/vorwissen-beim-erkunden-demo), [Neugier und das Flackerlicht](https://github.com/sebastianhanisch-net/neugier-flackerlicht-demo) und [die Verfahrenswahl](https://github.com/sebastianhanisch-net/erkunden-verfahrenswahl-demo).

## Was man sieht

1. **Was sieht besser aus?** Zwei Balken: der Wert der Aktion, die der Lerner gerade zum ersten Mal probiert hat, gegen den Wert der unprobierten, für einstellbaren Startwert Q₀ und Zählbonus β. Darunter ein Lauf im Gang mit 12 Feldern mit denselben Werten.
2. **Die Karte:** Startwert × Zählbonus, vorgerechnet, für den Gang mit 8 und 12 Feldern und mit Rutschen. Eine Linie β = Q₀/100 zeigt, bis wohin das Unprobierte nach dem ersten Versuch besser aussieht.
3. **Antriebe im Vergleich:** nur Würfeln (ε), Startwert allein, Startwert mit Zählbonus, mit Zeitbonus (Kontrolle), Zählbonus und Wahlbonus ohne Startwert, vorgerechnet für sieben Aufgaben (Gang mit 8, 12, 16 Feldern, Lager mit 2 und 3 Räumen, mit und ohne Rutschen).

**Zählbonus** β/√N: N zählt, wie oft die Aktion in diesem Feld gewählt wurde, die laufende Wahl mitgezählt; der Bonus wird zur Belohnung addiert. **Wahlbonus** c/√N zählt nur beim Auswählen, Unprobiertes zuerst. **Zeitbonus** β/√(t+1): hängt nur von der Schrittzahl t ab und unterscheidet weder Felder noch Aktionen. **Gelöst** heißt: die Politik erreicht mindestens 95 % vom Bestwert, nachdem die Belohnung einmal gesehen wurde (im Lager wird das nur alle 10 Schritte, später alle 1 % der Schrittzahl geprüft).

## Befunde (gemessen)

**Kernaussage:** Ein Zählbonus, der auf die Belohnung addiert wird, sperrt den Lerner bei Startwert 0 ein. Für den ersten Versuch muss etwas anderes sorgen: ein Startwert, der groß gegen den Bonus ist, ε oder ein Bonus, der schon bei der Wahl zählt. Bei je für sich abgestimmten Einstellungen brachte der Zählbonus zum Startwert höchstens das 1,29-Fache (bei zu großem festem Startwert in der Karte bis knapp 1,6-fach). Im Gang mit Rutschen brachte er nichts: in den 30 Messläufen 335 gegen 253,5 Schritte, auf 300 weiteren Läufen 330,5 gegen 311,5; der große Abstand der 30 Läufe ist also nicht belastbar.

**Messung der Antriebe:** Jede Einstellung ist auf den Zufalls-Seeds 1100 bis 1129 abgestimmt (zuerst die wenigsten Läufe ohne Lösung, dann der kleinste Median) und auf 30 anderen Läufen (3000 bis 3029) gemessen. Liegt die beste Einstellung am Rand ihres Rasters, wurde es erweitert, soweit die Wertefolge reicht. Budget je Lauf: 100 000 Schritte, Gang mit 12 Feldern 200 000, mit 16 Feldern 400 000. Zahlen: Median der Schritte bis gelöst, in Klammern die Läufe ohne Lösung.

| Aufgabe | Nur Würfeln (ε) | Startwert allein | Startwert + Zählbonus | Startwert + Zeitbonus (Kontrolle) | Zählbonus ohne Startwert | Wahlbonus ohne Startwert |
|---|---|---|---|---|---|---|
| Gang, 8 Felder | 703,5 | 73,5 | 60 | 59,5 | nie (29) | 724 |
| Gang, 12 Felder | 15 497,5 | 135 | 121 | 117,5 | nie (30) | 12 409 |
| Gang, 16 Felder | 270 733,5 (5) | 258 | 209 | 207 | nie (30) | 201 844,5 |
| Gang, 12 Felder, mit Rutschen | 13 164 | 253,5 | 335 | 268 | nie (30) | 13 552 |
| Lager, 2 Räume | 2 960,5 | 1 621 | 1 258 (1) | 1 325,5 | nie (30) | 3 429 |
| Lager, 2 Räume, mit Rutschen | 3 514,5 | 18 596,5 | 17 961 | 14 584,5 | nie (30) | 3 395,5 |
| Lager, 3 Räume | 9 759,5 | 4 604,5 (1) | 4 450,5 (2) | 3 379 | nie (30) | 10 780,5 |

**Nachmessung:** dieselben Einstellungen auf 300 weiteren Läufen (Zufalls-Seeds 5000 bis 5299), Median, in Klammern die Läufe ohne Lösung von 300.

| Nachmessung | Startwert allein | Startwert + Zählbonus | Startwert + Zeitbonus |
|---|---|---|---|
| Gang, 8 Felder | 66 | 57 | 60 |
| Gang, 12 Felder | 147,5 | 118 | 123,5 |
| Gang, 16 Felder | 257 | 202,5 | 204 |
| Gang, 12 Felder, mit Rutschen | 311,5 | 330,5 | 309,5 |
| Lager, 2 Räume | 1 661 (7) | 1 294 (6) | 1 306 (8) |
| Lager, 2 Räume, mit Rutschen | 18 875 | 18 875 | 17 007,5 |
| Lager, 3 Räume | 4 319 (9) | 4 235 (10) | 3 249 (10) |

| Frage | Befund |
|---|---|
| Zählbonus ohne Startwert? | In den sieben Aufgaben löst er in 29 bis 30 von 30 Läufen nie. Die Größe β ändert daran nichts: Die erste Wahl je Feld wird immer wiederholt (für den Gang ohne Rutschen: Satz A). |
| Bringt der Zählbonus zum Startwert etwas? | Im Gang ohne Rutschen und im Lager mit 2 Räumen ohne Rutschen ist der Lerner damit 1,12- bis 1,29-mal so schnell (auf 300 weiteren Läufen 1,16- bis 1,28-mal), im Lager mit 3 Räumen und im Lager mit Rutschen praktisch gleich schnell, im Gang mit Rutschen nicht schneller. |
| Kommt dieser Gewinn vom Zählen? | Dafür braucht es meist kein Zählen: Der Zeitbonus, der nichts zählt, braucht in allen sieben Aufgaben höchstens rund 5 % mehr Schritte als der Zählbonus, in den 30 Messläufen wie auf 300 weiteren. Im Lager mit 3 Räumen braucht er 24 % weniger (weitere Läufe: 23 %). Im Gang und im Lager mit Rutschen waren es in den Messläufen rund 20 % weniger, auf weiteren Läufen nur 6 und 10 %. Im Lager mit 2 Räumen sind beide etwa gleich (5 % Unterschied, auf weiteren Läufen 1 %). |
| Wie wirkt ein Zählbonus mit ε statt Startwert? | Im Gang mit 12 Feldern ist er 6,6-mal so schnell wie reines Würfeln, mit 16 Feldern 39-mal. Im Lager wählt die Abstimmung ε = 1: Der Weg ist reines Würfeln, der Bonus ändert nur, was gelernt wird (1,27-mal langsamer bis 1,35-mal so schnell wie die Würfeln-Zeile mit eigener Lernrate). Gegenüber einem Zeitbonus mit ε ist er je nach Aufgabe 0,88- bis 1,72-mal so schnell (am meisten im Gang mit 16 Feldern). |
| Findet ein Wahlbonus die Belohnung ohne Startwert? | Ja, in allen Aufgaben. Im Gang ohne Rutschen ist er aber nur 0,97- bis 1,34-mal so schnell wie Würfeln und mit 10-mal (8 Felder), 92-mal (12) und 782-mal (16) so vielen Schritten wie mit Startwert. Im Lager sind es 2,1- bis 2,3-mal so viele, mit Rutschen dagegen ist er 5,5-mal so schnell wie der Startwert. |
| Kostet Rutschen beim Startwert Tempo? | Ja: Startwert allein braucht im Lager mit 2 Räumen 18 596,5 statt 1 621 Schritte, im Gang mit 12 Feldern 253,5 statt 135. Im Lager mit Rutschen sind dann reines Würfeln (3 514,5) und Wahlbonus mit Startwert (2 167,5) schneller. |

**Die Karte Startwert × Zählbonus** (Gang, Lernrate 1, mit Rutschen 0,5; 30 Läufe je Zelle, höchstens 20 000 Schritte): Am ersten Besuch eines Felds (solange im nächsten Feld noch eine Aktion unprobiert ist) sieht das Unprobierte genau dann besser aus, wenn β < Q₀/100. Die Linie markiert nur diesen ersten Besuch; sie trennt nicht gelöst von ungelöst. Unter ihr lösen im Gang mit 8 und 12 Feldern alle 36 Zellen mit Bonus in allen Läufen, im Median schneller als ohne Bonus; mit Rutschen lösen 32 von 36 in allen Läufen, in den übrigen fehlen höchstens 4 Läufe, und der Median ist höchstens 1,19-mal so groß wie ohne Bonus. Bei β ab dem Dreifachen der Linie brauchen 44 (8 Felder), 40 (12) und 36 (mit Rutschen) von 45 Zellen im Median mindestens dreimal so viele Schritte wie ohne Bonus oder lösen in mindestens der Hälfte der Läufe gar nicht.

## Zwei Sätze für den Gang ohne Rutschen

**Satz A (Bonus in der Belohnung, Startwert 0).** Nach der ersten Wahl in einem Feld ist die probierte Aktion die einzige mit positivem Wert und wird danach immer gewählt. War sie falsch, wird die richtige nie probiert. Gelöst wird also genau dann, wenn alle L ersten Wahlen richtig sind (Wahrscheinlichkeit 2⁻ᴸ), und zwar in Schritt L, für jeden Bonus über null in der Belohnung (auch den Zeitbonus) und jede Lernrate. Nachgezählt über 4 000 Zufalls-Seeds (3000 bis 6999) je Länge und drei Einstellungen: 967, 253, 68 und 14 gelöste Läufe bei L = 2, 4, 6 und 8 (erwartet 1 000, 250, 62,5 und 15,6), kein Lauf weicht von der Vorhersage ab.

**Satz B (Bonus nur bei der Wahl, Startwert 0).** Solange noch keine Belohnung kam, sind alle Werte 0 und die Wahl hängt nur an den Zählern: Die erste Belohnung kommt im Mittel in Schritt 2ᴸ − 1 + L/2. Nachgezählt mit 2 000 Zufalls-Seeds (3000 bis 4999) für L = 2, 4, …, 12, Abweichung je unter 1,1 Standardfehlern.

Beide Sätze sind eigene Rechnungen. Dass ein Bonus auf die Belohnung nur aufwertet, was schon gewählt wurde, und bei Startwert 0 nicht zum Ausprobieren führt, beschreiben auch Rashid und Ko-Autoren (2020).

## Von Hand mitrechnen

Gang mit 2 Feldern, richtig ist Aktion 0, Lernrate 1, der erste Zufallsgriff wählt die falsche Aktion. Bonus β = 1 ohne Startwert: Q(Feld 1, falsch) = 1, im zweiten Schritt 1/√2 + 0,99 · 1 ≈ 1,697; in 1 000 Schritten keine Belohnung. Mit Startwert 1 und ohne Bonus ist die falsche Aktion nach dem ersten Schritt nur 0,99 wert; fallen die weiteren Gleichstände richtig, kommt die Belohnung in Schritt 3. Mit Bonus 0,005 bleibt sie bei 0,995 unter 1. Mit 0,02 liegt sie bei 1,01 darüber und wird zunächst wiederholt; erst nach zehn Fehlversuchen fällt sie unter 1, die Belohnung kommt in Schritt 12. Die Rechnung steht in `tests/test_hand.py`.

## Grenzen

* Tabellarisch und klein. In großen Räumen kann man nicht einzeln zählen; Näherungen sind hier nicht gemessen.
* Die Sätze A und B gelten für den Gang ohne Rutschen.
* Die Grenze β = Q₀/100 gilt für den **ersten** Besuch eines Felds und jede Lernrate, solange im nächsten Feld noch eine Aktion unprobiert ist; sie hängt an der Abzinsung 0,99.
* „Zählen bringt wenig“ gilt für diese Aufgaben, diese Bonusform und diese Raster, nicht allgemein.
* Keine Aussage über Verfahren mit Garantie (eigene Lernrate, Konfidenzbonus) und nicht über MBIE-EB (modellbasiert).
* Kein Studium des Startwerts selbst: wo er kippt, zeigt [Spärliche und dichte Belohnung](https://github.com/sebastianhanisch-net/sparse-dicht-demo).

Literatur (in Teilen gelesen, die genutzten Stellen am Volltext):

* Koenig und Simmons (1996), *The Effect of Representation and Knowledge on Goal-Directed Exploration with Reinforcement-Learning Algorithms*, Machine Learning 22: Zufallslauf bei Startwert 0, höchstens polynomial viele Schritte bis zum Ziel bei Startwert 1 (Welt ohne Zufall, Lernrate 1, Ziel von überall erreichbar).
* Strehl (2007), *Probably Approximately Correct (PAC) Exploration in Reinforcement Learning*, Dissertation, Rutgers: MBIE-EB, der Zählbonus in einem gelernten Modell.
* Bellemare und Ko-Autoren (2016), *Unifying Count-Based Exploration and Intrinsic Motivation*, arXiv:1606.01868: Zählbonus auf die Belohnung in großen Räumen, mit Pseudo-Zählern.
* Rashid und Ko-Autoren (2020), *Optimistic Exploration even with a Pessimistic Initialisation*, arXiv:2002.12174: ein Bonus auf die Belohnung wertet nur schon Gewähltes auf.

## Lokal starten

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Tests und Neurechnen

```bash
pip install -r requirements-dev.txt
pytest tests/ -q
```

Die Suite hat 218 Tests (Handrechnung, zweite Rechenwege, Eigenschaften, App mit AppTest, Zahlen dieser README gegen die vorgerechneten Dateien). Messreihen neu rechnen (mit 3 Prozessen auf dem Entwicklungsrechner etwa eine bis anderthalb Stunden):

```bash
python tools/zoo_messen.py alle --prozesse 3
```

## Aufbau

| Datei | Inhalt |
|---|---|
| `app.py` | Streamlit-Oberfläche |
| `rw_rng.py`, `ek_welt.py`, `ek_lerner.py`, `ek_mess.py`, `ek_bonus.py`, `ek_mbie.py`, `ek_raster.py` | gemeinsamer Kern der Reihe (Zufall, Welten, Lerner, Abstimmen und Raster) |
| `zoo_core.py`, `zoo_saetze.py` | Aufgaben, Antriebe und Raster dieser Demo; die beiden Sätze |
| `zoo_antriebe.csv`, `zoo_karte.csv`, `zoo_saetze.csv`, `zoo_nachmessung.csv`, `zoo_tabellen.py` | vorgerechnete Messungen und wie sie gelesen werden |
| `tools/zoo_messen.py` | erzeugt die vier Dateien neu |
| `zoo_figuren.py`, `zoo_evaluation.py`, `zoo_texte.py`, `zoo_presets.py`, `zoo_layout.py`, `zoo_constants.py` | Bilder, Sätze zum Ergebnis, Texte, Schnellstart und Permalink, Layout, feste Werte |

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Erkunden bei seltener Belohnung](https://sebastianhanisch.net/konzepte-erkunden.html).
