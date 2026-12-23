"""Die gemeinsamen Kerndateien der Reihe sind wörtliche Kopien und dürfen nicht geändert werden (Zeilenenden normalisiert)."""

import hashlib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

SHA256 = {
    "rw_rng.py": "12aabc8f8334f6e1f9915df2242943aab808ded385e3e295c77371dbb744f6cd",
    "ek_welt.py": "49605cbdc2798d80fc677ff8af6987db24bc76bb75b80688716826580281b1b8",
    "ek_lerner.py": "11a615a5b240ac69a67024887111257b589b541df0d450dff12109b5f45c1f2f",
    "ek_mess.py": "beba87e4017cc1de569ca88df3e8d9c01f27e8b862d2b7e84e41a639fcb60582",
    "ek_bonus.py": "2ec8b644cb07a779752e864c70af27bec8c71f37a743d18b985eb671693ef0cc",
    "ek_mbie.py": "23e377f48f4d7d977cdf173e32ca1728d95a3f91a635aa25a2b3d7eb3838ea57",
    "ek_raster.py": "614499ff9d9a334829076bab705919932dbd22a0db39d53d6258178ee784d5eb",
}


@pytest.mark.parametrize("name", list(SHA256))
def test_kerndatei_unveraendert(name):
    daten = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(daten).hexdigest() == SHA256[name]
