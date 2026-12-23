"""Layout: fester Kopf, Schnellstart oben in der Seitenleiste, aktives Preset hervorgehoben, höchstens zwei Regler je Reiter.

Ein Preset legt Startwert und Zählbonus fest (Reiter 1). Die Auswahl der Aufgabe in den Reitern 2 und 3 gehört bewusst nicht dazu."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import zoo_constants as C
import zoo_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")
REGLER_ARTEN = ("select_slider", "selectbox", "radio", "toggle")
ANDERER_WERT = {"q0": 10.0, "beta": 1.0}


def _app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=300)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _typen(at) -> dict:
    return {b.label: b.proto.type for b in at.sidebar.button if b.label in C.PRESETS}


def _regler(at, key):
    for art in REGLER_ARTEN:
        try:
            return getattr(at, art)(key=key)
        except KeyError:
            continue
    raise AssertionError(f"Regler {key} fehlt")


def test_presets_stehen_in_der_seitenleiste_und_nicht_im_hauptbereich():
    at = _app()
    assert [b.label for b in at.sidebar.button][: len(C.PRESETS)] == list(C.PRESETS)
    assert not [b for b in at.main.button if b.label in C.PRESETS]


def test_titel_steht_im_festen_kopf():
    at = _app()
    assert "st-key-kopf" in " ".join(h.proto.body for h in at.get("html"))
    assert at.title[0].value


def test_hoechstens_zwei_regler_je_reiter():
    at = _app()
    seite = {w.key for art in REGLER_ARTEN for w in getattr(at.sidebar, art) if w.key}
    assert seite == {"q0", "beta"}                                    # Reiter 1
    haupt = {w.key for art in REGLER_ARTEN for w in getattr(at.main, art) if w.key}
    assert haupt == {"aufgabe_karte", "aufgabe_vergleich"}           # Reiter 2 und 3: je einer
    assert not [w for art in ("slider", "number_input", "checkbox", "text_input") for w in getattr(at, art)]


def test_beim_start_ist_genau_das_standard_preset_hervorgehoben():
    assert [n for n, typ in _typen(_app()).items() if typ == "primary"] == [next(iter(C.PRESETS))]


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_angeklicktes_preset_ist_hervorgehoben_und_setzt_seine_werte(name):
    at = _app()
    for key, wert in ANDERER_WERT.items():
        _regler(at, key).set_value(wert)
    at.run()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception
    assert _regler(at, "q0").value == C.PRESETS[name]["q0"]
    assert _regler(at, "beta").value == C.PRESETS[name]["beta"]
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]
    at.run()
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]


@pytest.mark.parametrize("key", list(P.PRESET_KEYS.values()))
def test_jede_aenderung_eines_preset_reglers_hebt_die_hervorhebung_auf(key):
    at = _app()
    _regler(at, key).set_value(ANDERER_WERT[key]).run()
    assert not at.exception
    assert "primary" not in _typen(at).values()


@pytest.mark.parametrize("key,wert", [("aufgabe_karte", "gang8"), ("aufgabe_vergleich", "lager3")])
def test_aufgabenwahl_laesst_das_preset_markiert(key, wert):
    at = _app()
    _regler(at, key).set_value(wert).run()
    assert not at.exception
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [next(iter(C.PRESETS))]
