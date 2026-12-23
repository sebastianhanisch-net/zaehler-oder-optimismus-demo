"""Die Plotly-Abbildungen. Alle Achsen fest (fixedrange), damit das Scrollen am Telefon nicht im Bild hängen bleibt."""

import math

import plotly.graph_objects as go

import zoo_constants as C
import zoo_core as K
import zoo_evaluation as E
import zoo_tabellen as T


def _fest(fig, **layout):
    fig.update_layout(margin=dict(l=10, r=10, t=30, b=10), **layout)
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def erster_besuch(probiert, unprobiert):
    """Zwei Balken ab null: Wert der gerade probierten und der unprobierten Aktion."""
    fig = go.Figure(go.Bar(
        x=["gerade probiert", "noch nicht probiert"], y=[probiert, unprobiert], text=[E.wert(probiert), E.wert(unprobiert)], textposition="outside",
        marker_color=[C.FARBE_PROBIERT, C.FARBE_UNPROBIERT], hoverinfo="skip"))
    oben = max(probiert, unprobiert)
    fig.add_hline(y=unprobiert, line=dict(color=C.FARBE_UNPROBIERT, dash="dot", width=1))
    fig.update_yaxes(range=[0, oben * 1.25 if oben > 0 else 1.0], title="Wert der Aktion")
    return _fest(fig, height=300, showlegend=False)


def spur(erg, laenge):
    """Feld vor jedem Schritt, für die ersten BILD_SCHRITTE Schritte; ein Stern markiert die erste Belohnung."""
    felder = erg["feld"][: C.BILD_SCHRITTE]
    schritte = list(range(1, len(felder) + 1))
    fig = go.Figure(go.Scatter(x=schritte, y=felder, mode="lines", line=dict(color=C.FARBE_UNPROBIERT, width=1), name="Feld",
                               hovertemplate="Schritt %{x}: Feld %{y}<extra></extra>"))
    t = erg["treffer"]
    if t is not None and t <= len(felder):
        fig.add_trace(go.Scatter(x=[t], y=[laenge + 1], mode="markers", marker=dict(symbol="star", size=14, color=C.FARBE_ZIEL), name="erste Belohnung",
                                 hovertemplate="Schritt %{x}: Belohnung<extra></extra>"))
    fig.add_hline(y=laenge + 1, line=dict(color=C.FARBE_ZIEL, dash="dash", width=1), annotation_text="Ziel", annotation_position="top left")
    fig.update_yaxes(range=[0.5, laenge + 1.8], title="Feld", tickvals=[1, laenge // 2, laenge])
    fig.update_xaxes(range=[0, max(len(felder), 2) + 1], title="Schritt")
    return _fest(fig, height=300, showlegend=False)


def karte(aufgabe):
    """Wärmekarte Startwert x Bonus: Farbe = log10 des Medians, grau = nie (Median über dem Budget), Text = Median und Ausfälle."""
    zellen = T.karte()
    x = [E.regler(b) for b in K.KARTE_BETA]
    y = [E.regler(q) for q in K.KARTE_Q0]
    z, text, hinweis = [], [], []
    for q0 in K.KARTE_Q0:
        zz, tt, hh = [], [], []
        for beta in K.KARTE_BETA:
            zelle = zellen[(aufgabe, q0, beta)]
            md, nie = zelle["median"], zelle["nie"]
            zz.append(math.log10(md) if math.isfinite(md) else None)
            tt.append(E.zellentext(md, nie))
            hh.append(f"Q₀ = {E.regler(q0)}, β = {E.regler(beta)}<br>Median {E.schritte(md)}, ohne Lösung {nie} von 30")
        z.append(zz)
        text.append(tt)
        hinweis.append(hh)
    fig = go.Figure()
    fig.add_trace(go.Heatmap(x=x, y=y, z=[[0] * len(x) for _ in y], colorscale=[[0, "#bdbdbd"], [1, "#bdbdbd"]], showscale=False, hoverinfo="skip"))
    fig.add_trace(go.Heatmap(x=x, y=y, z=z, customdata=hinweis, hovertemplate="%{customdata}<extra></extra>", colorscale="Viridis_r",
                             zmin=1.6, zmax=math.log10(K.KARTE_BUDGET), colorbar=dict(title=dict(text="Schritte", side="top"), tickvals=[2, 3, 4], ticktext=["100", "1 000", "10 000"])))
    # Beschriftungen und Grenzlinie gesammelt setzen: einzeln angefügt dauert das Bild mehrere Sekunden.
    beschriftungen = [dict(x=beta, y=q0, text=text[i][j], showarrow=False, font=dict(size=10, color="#111111"), bgcolor="rgba(255,255,255,0.75)")
                      for i, q0 in enumerate(y) for j, beta in enumerate(x)]
    # Grenzlinie beta = Q0/100 zwischen den Zellen: je Zeile senkrecht hinter der letzten Spalte darunter, dazwischen waagrecht.
    grenzen = [sum(1 for b in K.KARTE_BETA if T.unter_der_linie(q0, b)) - 0.5 if q0 > 0 else -0.5 for q0 in K.KARTE_Q0]
    linien = []
    rot = dict(color="#d62728", width=3)
    for i in range(len(y)):
        linien.append(dict(type="line", x0=grenzen[i], x1=grenzen[i], y0=i - 0.5, y1=i + 0.5, line=rot))
        if i + 1 < len(y) and grenzen[i] != grenzen[i + 1]:
            linien.append(dict(type="line", x0=grenzen[i], x1=grenzen[i + 1], y0=i + 0.5, y1=i + 0.5, line=rot))
    fig.update_xaxes(type="category", title="Zählbonus β")
    fig.update_yaxes(type="category", title="Startwert Q₀")
    return _fest(fig, height=520, annotations=beschriftungen, shapes=linien)


def vergleich(aufgabe):
    """Ein Balken je Antrieb: Median der Schritte (logarithmisch); Antriebe, die nie lösen (Median), als schraffierter Balken bis zum Budget."""
    _, budget = K.ANTRIEB_AUFGABEN[aufgabe]
    namen, werte, texte, muster, farben = [], [], [], [], []
    for antrieb in reversed(K.ANTRIEBE_HAUPT):
        z = T.zelle(aufgabe, antrieb)
        nie = z["median"] == math.inf
        namen.append(K.ANTRIEB_NAMEN[antrieb])
        werte.append(budget if nie else z["median"])
        texte.append(E.balkentext(z["median"], z["nie"]))
        muster.append("/" if nie else "")
        farben.append(C.FARBE_GRAU if antrieb == "eps" else C.FARBE_ZEIT if antrieb == "zeit" else C.FARBE_PROBIERT if antrieb == "zahl0"
                      else C.FARBE_UNPROBIERT)
    fig = go.Figure(go.Bar(x=werte, y=namen, orientation="h", text=texte, textposition="outside", cliponaxis=False,
                           marker=dict(color=farben, pattern=dict(shape=muster)), hoverinfo="skip"))
    fig.update_xaxes(type="log", title="Schritte bis gelöst (Median über 30 Läufe, logarithmisch)", range=[1, math.log10(budget) + 1.1])
    fig.update_yaxes(automargin=True)
    return _fest(fig, height=320, showlegend=False)
