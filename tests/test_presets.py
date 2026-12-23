"""Presets: Vollständigkeit, Werte auf den Reglerstufen, und die Hilfetexte sagen, was wirklich passiert."""

import zoo_constants as C
import zoo_core as K
import zoo_presets as P


def test_jedes_preset_hat_hilfe_und_alle_werte():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert preset["q0"] in C.Q0_STUFEN and preset["beta"] in C.BETA_STUFEN
        assert C.PRESET_HELP[name]


def test_standard_ist_das_erste_preset():
    erstes = next(iter(C.PRESETS.values()))
    assert erstes == {"q0": C.DEFAULT_Q0, "beta": C.DEFAULT_BETA}


def test_stufen_sind_zeilen_und_spalten_der_karte():
    assert C.Q0_STUFEN == K.KARTE_Q0 and C.BETA_STUFEN == K.KARTE_BETA


def test_die_presets_zeigen_was_ihr_name_sagt():
    eingesperrt = K.spur(**C.PRESETS["Bonus ohne Startwert"])
    assert eingesperrt["treffer"] is None and eingesperrt["geloest_nach"] is None
    klein = K.spur(**C.PRESETS["Kleiner Startwert, kleiner Bonus"])
    gross = K.spur(**C.PRESETS["Bonus zu groß"])
    assert klein["geloest_nach"] is not None
    assert gross["geloest_nach"] is None or gross["geloest_nach"] > 3 * klein["geloest_nach"]
    assert K.erster_besuch(**C.PRESETS["Kleiner Startwert, kleiner Bonus"])[0] < 1.0
    assert K.erster_besuch(**C.PRESETS["Bonus zu groß"])[0] > 1.0
