"""Gemeinsame Einstellungen und die Handinstanz (Gang mit 2 Feldern, richtig ist Aktion 0, feste Zufallszahlen)."""

import os
import sys
from pathlib import Path

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np  # noqa: E402
import pytest  # noqa: E402

import ek_bonus  # noqa: E402
from ek_welt import STROM_TIE, gang  # noqa: E402


def pytest_configure(config):
    config.addinivalue_line("markers", "slow: rechnet länger (Stichproben der Messreihe)")


def hand_welt(spec, seed):
    """Gang L, richtig ist in jedem Feld Aktion 0 (Belohnung nach L richtigen Schritten)."""
    L = spec[1]
    w = gang(L, 0.0, 0)
    w.korrekt = [0] * L
    w.nxt = [[(s + 1 if s < L - 1 else 0), 0] for s in range(L)]
    w.rew = [[(1.0 if s == L - 1 else 0.0), 0.0] for s in range(L)]
    return w


def hand_quelle(tie):
    """Zufallszahlen von Hand: für den Gleichstand die Liste `tie` (ab 0.0 weiter), alle anderen Ströme 0."""
    def fabrik(seed):
        def q(strom, t0, n):
            werte = tie if strom == STROM_TIE else []
            return np.array([werte[t] if t < len(werte) else 0.0 for t in range(t0, t0 + n)])
        return q
    return fabrik


@pytest.fixture
def hand(monkeypatch):
    """lauf(tie, budget, **Antriebe): ein Lauf des Bonus-Lerners auf der Handwelt mit festen Zufallszahlen."""
    def lauf(tie, budget, **kw):
        monkeypatch.setattr(ek_bonus, "welt", hand_welt)
        monkeypatch.setattr(ek_bonus, "_standard_quelle", hand_quelle(tie))
        return ek_bonus.bonus_lauf(("gang", 2, 0.0), 0, budget, 1.0, **kw)
    return lauf
