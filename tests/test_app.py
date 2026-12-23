"""Die ganze App mit AppTest: jedes Preset, die Ränder der Regler, jede Aufgabe, Permalink, Kennzahlen."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import zoo_constants as C
import zoo_core as K
import zoo_evaluation as E

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def _app(**query) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=300)
    for k, v in query.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _metrik(at, label):
    return next(m.value for m in at.metric if m.label == label)


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_kennzahlen_der_presets(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception
    erg = K.spur(**C.PRESETS[name])
    assert _metrik(at, "Erste Belohnung") == ("keine" if erg["treffer"] is None else f"Schritt {E.tausend(erg['treffer'])}")
    assert _metrik(at, "Gelöst") == ("nicht" if erg["geloest_nach"] is None else f"Schritt {E.tausend(erg['geloest_nach'])}")
    art, text = E.verdict_erster_besuch(**C.PRESETS[name])
    assert any(text == k.value for k in getattr(at, art))


@pytest.mark.parametrize("q0", [C.Q0_STUFEN[0], C.Q0_STUFEN[-1]])
@pytest.mark.parametrize("beta", [C.BETA_STUFEN[0], C.BETA_STUFEN[-1]])
def test_raender_der_regler(q0, beta):
    at = _app(q0=str(q0), beta=str(beta))
    assert at.sidebar.select_slider(key="q0").value == q0 and at.sidebar.select_slider(key="beta").value == beta


@pytest.mark.parametrize("karte", list(K.KARTEN))
def test_jede_karte(karte):
    at = _app(karte=karte)
    assert at.radio(key="aufgabe_karte").value == karte
    assert any("Vorgerechnet" in c.value for c in at.caption)


@pytest.mark.parametrize("aufgabe", list(K.AUFGABE_LISTE))
def test_jede_vergleichsaufgabe(aufgabe):
    at = _app(aufgabe=aufgabe)
    assert at.selectbox(key="aufgabe_vergleich").value == aufgabe
    art, text = E.verdict_vergleich(aufgabe)
    assert any(text == k.value for k in getattr(at, art))


def test_permalink_wird_eingerastet_und_unlesbares_ignoriert():
    at = _app(q0="0.9", beta="0.015", karte="nix", aufgabe="??")
    assert at.sidebar.select_slider(key="q0").value == 1.0
    assert at.sidebar.select_slider(key="beta").value == 0.01
    assert at.radio(key="aufgabe_karte").value == C.DEFAULT_KARTE
    assert at.selectbox(key="aufgabe_vergleich").value == C.DEFAULT_VERGLEICH
    at = _app(q0="abc", beta="nan")
    assert at.sidebar.select_slider(key="q0").value == C.DEFAULT_Q0
    assert at.sidebar.select_slider(key="beta").value == C.DEFAULT_BETA


def test_adresszeile_spiegelt_die_einstellungen():
    at = _app()
    at.sidebar.select_slider(key="q0").set_value(1.0).run()
    assert at.query_params["q0"] in ("1.0", ["1.0"])
    assert at.query_params["beta"] in ("0.1", ["0.1"])


def test_drei_reiter_und_die_klapptexte():
    at = _app()
    assert [t.label for t in at.tabs] == ["1 · Was sieht besser aus?", "2 · Die Karte", "3 · Antriebe im Vergleich"]
    labels = [e.label for e in at.expander]
    assert labels[0] == "So funktioniert die Demo"
    assert labels[-3:] == ["🔬 Fachteil: Sätze, Kontrolle, alle Zahlen", "🚧 Wo die Annahmen enden", "📐 Mathematische Formulierung"]
