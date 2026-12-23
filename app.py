"""Woher kommt der Antrieb? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Reihe „Erkunden bei seltener Belohnung“. Bringt ein Bonus für selten Probiertes den Lerner zur seltenen Belohnung? Die Demo zeigt an einem Gang
und einem Lager, wann er einsperrt, wann er nützt und was stattdessen für den ersten Versuch sorgt.

Lauffähig mit: streamlit run app.py
"""
# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)

import os

# BLAS auf einen Thread: muss vor dem ersten numpy-Import stehen (np.linalg.solve ist bei überbuchten Kernen sehr langsam).
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import streamlit as st

import zoo_constants as C
import zoo_core as K
import zoo_evaluation as E
import zoo_figuren as F
import zoo_texte as X
from zoo_layout import dunkles_design, kopf_css
from zoo_presets import init_session_state_defaults, load_permalink_settings, sidebar_presets, sync_query_params

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Woher kommt der Antrieb? – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False, max_entries=120)
def _lauf(q0, beta):
    return K.spur(q0, beta)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in zoo_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧭 Woher kommt der Antrieb?")
st.markdown(X.INTRO)

with st.expander("So funktioniert die Demo", expanded=True):
    st.markdown(X.SO_FUNKTIONIERT)

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Beispiel zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()
    st.header("⚙️ Einstellungen")
    st.caption("Gelten für Reiter 1.")
    q0 = st.select_slider("Startwert Q₀", options=list(C.Q0_STUFEN), format_func=E.regler, key="q0",
                          help="Den Wert hat jede Aktion am Anfang. Ein Wert über 0 lässt Unprobiertes gut aussehen, solange der Bonus unter Q₀/100 bleibt.")
    beta = st.select_slider("Zählbonus β", options=list(C.BETA_STUFEN), format_func=E.regler, key="beta",
                            help="Der Bonus β/√N wird zur Belohnung addiert; N zählt, wie oft die Aktion in diesem Feld gewählt wurde, die laufende Wahl mitgezählt.")

tab1, tab2, tab3 = st.tabs(["1 · Was sieht besser aus?", "2 · Die Karte", "3 · Antriebe im Vergleich"])

# --- Reiter 1 ---------------------------------------------------------------------------------------------------------------------------------
with tab1:
    st.markdown(X.REITER1_TEXT)
    probiert, unprobiert = K.erster_besuch(float(q0), float(beta))
    st.plotly_chart(F.erster_besuch(probiert, unprobiert), width="stretch", key="bild_besuch", config={"displayModeBar": False})
    st.caption(X.formel_zeile(float(q0), float(beta)))
    art, text = E.verdict_erster_besuch(float(q0), float(beta))
    getattr(st, art)(text)
    st.subheader("Und was passiert dann?")
    erg = _lauf(float(q0), float(beta))
    m1, m2, m3 = st.columns(3)
    m1.metric("Erste Belohnung", "keine" if erg["treffer"] is None else f"Schritt {E.tausend(erg['treffer'])}")
    m2.metric("Gelöst", "nicht" if erg["geloest_nach"] is None else f"Schritt {E.tausend(erg['geloest_nach'])}")
    m3.metric("Am weitesten gekommen", f"Feld {max(erg['feld'])} von {K.LIVE_L}")
    st.plotly_chart(F.spur(erg, K.LIVE_L), width="stretch", key="bild_spur", config={"displayModeBar": False})
    st.caption(X.lauf_hinweis(bild=C.BILD_SCHRITTE))
    art, text = E.verdict_lauf(erg, float(q0), float(beta))
    getattr(st, art)(text)

# --- Reiter 2 ---------------------------------------------------------------------------------------------------------------------------------
with tab2:
    karte = st.radio("Aufgabe", list(K.KARTEN), format_func=K.AUFGABE_NAMEN.get, key="aufgabe_karte", horizontal=True)
    st.markdown("Jede Zelle ist eine Kombination aus Startwert und Zählbonus. **Wo wird der Gang gelöst, wo nicht?**")
    st.plotly_chart(F.karte(karte), width="stretch", key="bild_karte", config={"displayModeBar": False})
    st.caption(X.karte_hinweis(karte))
    art, text = E.verdict_karte(karte)
    getattr(st, art)(text)
    st.caption(X.KARTE_VERGLEICHBAR)

# --- Reiter 3 ---------------------------------------------------------------------------------------------------------------------------------
with tab3:
    aufgabe = st.selectbox("Aufgabe", list(K.AUFGABE_LISTE), format_func=K.AUFGABE_NAMEN.get, key="aufgabe_vergleich")
    st.markdown("Sechs Antriebe auf derselben Aufgabe. **Welcher bringt den Lerner am schnellsten zur Lösung?**")
    st.plotly_chart(F.vergleich(aufgabe), width="stretch", key="bild_vergleich", config={"displayModeBar": False})
    st.caption(X.vergleich_hinweis(aufgabe))
    art, text = E.verdict_vergleich(aufgabe)
    getattr(st, art)(text)
    st.markdown(X.einstellungen_tabelle(aufgabe, K.ANTRIEBE_HAUPT))

sync_query_params({"q0": float(q0), "beta": float(beta), "aufgabe_karte": karte, "aufgabe_vergleich": aufgabe})

st.markdown("---")
st.markdown(X.WEITER)

with st.expander("🔬 Fachteil: Sätze, Kontrolle, alle Zahlen"):
    st.markdown(X.FACHTEIL_SAETZE)
    st.markdown("**Satz A, nachgezählt** (Gang ohne Rutschen, Zufalls-Seeds 3000 bis 6999):")
    st.markdown(X.satz_a_tabelle())
    st.markdown("**Satz B, nachgezählt** (Schritt der ersten Belohnung; Zufalls-Seeds 3000 bis 4999, Lernrate 1 und c = 0,1; Lernrate 0,1 mit c = 10 "
                "ergibt dieselben Zahlen, denn vor der ersten Belohnung sind alle Werte 0):")
    st.markdown(X.satz_b_tabelle())
    st.markdown(X.FACHTEIL_KONTROLLE)
    st.markdown("**Alle Antriebe und Aufgaben** (Median der Schritte bis gelöst; in Klammern die Läufe ohne Lösung von 30):")
    st.markdown(X.gesamttabelle())
    st.markdown(X.raster_text())
    st.markdown(X.ABGRENZUNG)
    st.markdown(X.LITERATUR)

with st.expander("🚧 Wo die Annahmen enden"):
    st.markdown(X.GRENZEN)

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(X.MATHE)

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Erkunden bei seltener Belohnung](https://sebastianhanisch.net/konzepte-erkunden.html)."
)
