"""Erzeugt die vorgerechneten Dateien der Demo neu: zoo_antriebe.csv, zoo_karte.csv, zoo_saetze.csv, zoo_nachmessung.csv.

    python tools/zoo_messen.py alle [--prozesse 3] [--zwischen ORDNER]
    python tools/zoo_messen.py antriebe | karte | saetze | nachmessung

Antriebe: je Aufgabe und Antrieb auf den Zufalls-Seeds 1100 bis 1129 abgestimmt (zuerst die wenigsten Läufe ohne Lösung, dann
der kleinste Median, ek_mess.abstimmen_sicher), gemessen auf 3000 bis 3029. Liegt die beste Einstellung am Rand ihres Rasters,
wird das Raster erweitert und neu abgestimmt; die Zahl ohne Erweiterung steht als Zeile "basis" daneben.
Mit --zwischen werden fertige Zellen als JSON abgelegt und beim nächsten Aufruf nicht neu gerechnet."""

import argparse
import csv
import json
import math
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

os.environ["OMP_NUM_THREADS"] = "1"
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import zoo_core as K  # noqa: E402
import zoo_saetze as S  # noqa: E402
import zoo_tabellen as T  # noqa: E402
from ek_bonus import bonus_lauf  # noqa: E402
from ek_mess import MESS, abstimmen_sicher, median  # noqa: E402

SATZ_A_LAENGEN = (2, 4, 6, 8)
SATZ_A_SEEDS = range(3000, 7000)
SATZ_A_EINSTELLUNGEN = ((0.01, 1.0), (1.0, 0.1), (10.0, 0.5))      # (beta, alpha)
SATZ_B_LAENGEN = (2, 4, 6, 8, 10, 12)
SATZ_B_SEEDS = range(3000, 5000)
SATZ_B_EINSTELLUNGEN = ((1.0, 0.1), (0.1, 10.0))                    # (alpha, cw)


def text_zahl(x):
    return "nie" if x is None or x == math.inf else repr(float(x))


# ---------------------------------------------------------------------------------------------------------------- Antriebe

def _messen(antrieb, cfg, spec, budget):
    res = [K.antriebslauf(antrieb, cfg, spec, s, budget) for s in MESS]
    werte = [r["geloest_nach"] for r in res]
    md = median(werte)
    return {"geloest_nach": werte, "median": None if md == math.inf else md, "nie": sum(v is None for v in werte)}


def zelle(job):
    aufgabe, antrieb, ordner = job
    if ordner:
        datei = Path(ordner) / f"{aufgabe}_{antrieb}.json"
        if datei.is_file():
            return json.loads(datei.read_text(encoding="utf-8"))
    t0 = time.time()
    spec, budget = K.ANTRIEB_AUFGABEN[aufgabe]
    merk = {}

    def lauf_fn(cfg, seed):
        schluessel = (tuple(sorted(cfg.items())), seed)
        if schluessel not in merk:
            merk[schluessel] = K.antriebslauf(antrieb, cfg, spec, seed, budget)
        return merk[schluessel]

    raster = K.BASIS_RASTER[antrieb]
    basis = None
    for _ in range(12):
        cfg, _md, tune_nie = abstimmen_sicher(lauf_fn, raster)
        ergebnis = dict(cfg=cfg, tune_nie=tune_nie, tune_median=None if _md == math.inf else _md,
                        rand=[f"{n}={w}" for n, w, _ in K.am_rand(raster, cfg)], raster=len(raster))
        if basis is None:
            basis = ergebnis
        if tune_nie == 30:
            break                                           # nichts gelöst: ein größeres Raster hat keinen Anhaltspunkt
        raster, mehr = K.erweitern(raster, K.am_rand(raster, cfg))
        if not mehr:
            break
    for e in (basis, ergebnis):
        if "median" not in e:
            e.update(_messen(antrieb, e["cfg"], spec, budget))
    out = dict(aufgabe=aufgabe, antrieb=antrieb, final=ergebnis, basis=basis, sek=round(time.time() - t0, 1))
    if ordner:
        (Path(ordner) / f"{aufgabe}_{antrieb}.json").write_text(json.dumps(out), encoding="utf-8")
    return out


SPALTEN_A = ("aufgabe", "antrieb", "variante", "alpha", "q0", "beta", "cw", "eps", "raster", "rand", "tune_nie", "tune_median",
             "median", "nie", "geloest_nach")


def zeile_antrieb(z, variante):
    e = z[variante]
    cfg = e["cfg"]
    return dict(
        aufgabe=z["aufgabe"], antrieb=z["antrieb"], variante=variante, **{k: (repr(float(cfg[k])) if k in cfg else "") for k in ("alpha", "q0", "beta", "cw", "eps")},
        raster=e["raster"], rand=";".join(e["rand"]), tune_nie=e["tune_nie"], tune_median=text_zahl(e["tune_median"]), median=text_zahl(e["median"]), nie=e["nie"],
        geloest_nach=" ".join("-" if v is None else str(v) for v in e["geloest_nach"]))


def antriebe(prozesse, ordner):
    jobs = [(aufgabe, antrieb, ordner) for aufgabe in K.AUFGABE_LISTE for antrieb in K.ANTRIEBE]
    reihenfolge = {(a, b): i for i, (a, b, _) in enumerate(jobs)}
    fertig = []
    t0 = time.time()
    with Pool(prozesse) as pool:
        for z in pool.imap_unordered(zelle, jobs, chunksize=1):
            fertig.append(z)
            f = z["final"]
            print(f"[{len(fertig)}/{len(jobs)}] {z['aufgabe']} {z['antrieb']}: median={text_zahl(f['median'])} nie={f['nie']}/30 cfg={f['cfg']} "
                  f"tune_nie={f['tune_nie']} rand={f['rand']} raster={f['raster']} (basis median={text_zahl(z['basis']['median'])} nie={z['basis']['nie']}) "
                  f"{z['sek']} s", flush=True)
    fertig.sort(key=lambda z: reihenfolge[(z["aufgabe"], z["antrieb"])])
    with open(ROOT / "zoo_antriebe.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, SPALTEN_A, lineterminator="\n")
        w.writeheader()
        for z in fertig:
            w.writerow(zeile_antrieb(z, "final"))
            if z["basis"]["cfg"] != z["final"]["cfg"]:
                w.writerow(zeile_antrieb(z, "basis"))
    print(f"zoo_antriebe.csv geschrieben, {time.time() - t0:.0f} s", flush=True)


# ---------------------------------------------------------------------------------------------------------------- Nachmessung

def nach_job(job):
    aufgabe, antrieb, cfg = job
    spec, budget = K.ANTRIEB_AUFGABEN[aufgabe]
    werte = [K.antriebslauf(antrieb, cfg, spec, s, budget)["geloest_nach"] for s in K.NACH_SEEDS]
    md = median(werte)
    return dict(aufgabe=aufgabe, antrieb=antrieb, median=text_zahl(None if md == math.inf else md), nie=sum(v is None for v in werte),
                geloest_nach=" ".join("-" if v is None else str(v) for v in werte))


def nachmessung(prozesse):
    """Die in zoo_antriebe.csv gewählten Einstellungen auf 300 weiteren Läufen (Zufalls-Seeds 5000 bis 5299)."""
    T.antriebe.cache_clear()
    jobs = [(a, k, T.zelle(a, k)["cfg"]) for a in K.AUFGABE_LISTE for k in K.NACH_ANTRIEBE]
    t0 = time.time()
    with Pool(prozesse) as pool:
        zeilen = pool.map(nach_job, jobs, chunksize=1)
    with open(ROOT / "zoo_nachmessung.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ("aufgabe", "antrieb", "median", "nie", "geloest_nach"), lineterminator="\n")
        w.writeheader()
        w.writerows(zeilen)
    print(f"zoo_nachmessung.csv: {len(zeilen)} Zeilen, {time.time() - t0:.0f} s", flush=True)


# ---------------------------------------------------------------------------------------------------------------- Karte

def karte_zelle(job):
    aufgabe, q0, beta = job
    werte = [K.karte_lauf(aufgabe, q0, beta, s)["geloest_nach"] for s in MESS]
    md = median(werte)
    L, p, alpha = K.KARTEN[aufgabe]
    return dict(aufgabe=aufgabe, L=L, p=repr(p), alpha=repr(alpha), q0=repr(q0), beta=repr(beta), median=text_zahl(None if md == math.inf else md),
                nie=sum(v is None for v in werte), geloest_nach=" ".join("-" if v is None else str(v) for v in werte))


def karte(prozesse):
    jobs = [(a, q, b) for a in K.KARTEN for q in K.KARTE_Q0 for b in K.KARTE_BETA]
    t0 = time.time()
    with Pool(prozesse) as pool:
        zeilen = pool.map(karte_zelle, jobs, chunksize=1)
    with open(ROOT / "zoo_karte.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ("aufgabe", "L", "p", "alpha", "q0", "beta", "median", "nie", "geloest_nach"), lineterminator="\n")
        w.writeheader()
        w.writerows(zeilen)
    print(f"zoo_karte.csv: {len(zeilen)} Zellen, {time.time() - t0:.0f} s", flush=True)


# ---------------------------------------------------------------------------------------------------------------- Sätze

def satz_a_job(job):
    L, beta, alpha = job
    geloest = vorhergesagt = abweichungen = 0
    for seed in SATZ_A_SEEDS:
        soll = S.satz_a_vorhersage(L, seed)
        r = bonus_lauf(("gang", L, 0.0), seed, 20 * L, alpha, beta=beta)
        ist = r["geloest_nach"] is not None
        geloest += ist
        vorhergesagt += soll
        abweichungen += ist != soll or (ist and r["geloest_nach"] != L)
    return dict(satz="A", L=L, alpha=repr(alpha), beta=repr(beta), cw="", laeufe=len(SATZ_A_SEEDS), geloest=geloest, vorhergesagt=vorhergesagt,
                abweichungen=abweichungen, mittel="", se="", median="", erwartet=repr(len(SATZ_A_SEEDS) / 2 ** L))


def erste_belohnung(L, seed, alpha, cw):
    """Schritt der ersten Belohnung. Der Lerner rechnet sonst bis "gelöst" weiter; darum erst mit knappem Budget, bei Bedarf verdoppelt
    (die Zufallszahlen hängen nicht am Budget, der Schritt also auch nicht)."""
    budget = 2 ** L + 16
    while True:
        t = bonus_lauf(("gang", L, 0.0), seed, budget, alpha, cw=cw)["treffer"]
        if t is not None:
            return t
        budget *= 2


def satz_b_job(job):
    L, alpha, cw = job
    treffer = [erste_belohnung(L, s, alpha, cw) for s in SATZ_B_SEEDS]
    n = len(treffer)
    mittel = sum(treffer) / n
    se = math.sqrt(sum((x - mittel) ** 2 for x in treffer) / (n - 1) / n)
    return dict(satz="B", L=L, alpha=repr(alpha), beta="", cw=repr(cw), laeufe=n, geloest="", vorhergesagt="", abweichungen="", mittel=repr(mittel), se=repr(se),
                median=repr(float(median(treffer))), erwartet=repr(float(S.satz_b_formel(L))))


def saetze(prozesse):
    a = [(L, beta, alpha) for L in SATZ_A_LAENGEN for beta, alpha in SATZ_A_EINSTELLUNGEN]
    b = [(L, alpha, cw) for L in SATZ_B_LAENGEN for alpha, cw in SATZ_B_EINSTELLUNGEN]
    t0 = time.time()
    with Pool(prozesse) as pool:
        zeilen = pool.map(satz_a_job, a, chunksize=1) + pool.map(satz_b_job, b, chunksize=1)
    with open(ROOT / "zoo_saetze.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ("satz", "L", "alpha", "beta", "cw", "laeufe", "geloest", "vorhergesagt", "abweichungen", "mittel", "se", "median", "erwartet"),
                           lineterminator="\n")
        w.writeheader()
        w.writerows(zeilen)
    print(f"zoo_saetze.csv: {len(zeilen)} Zeilen, {time.time() - t0:.0f} s", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("was", choices=("antriebe", "karte", "saetze", "nachmessung", "alle"))
    ap.add_argument("--prozesse", type=int, default=3)
    ap.add_argument("--zwischen", default=None, help="Ordner für Zwischenergebnisse der Antriebe")
    args = ap.parse_args()
    if args.zwischen:
        Path(args.zwischen).mkdir(parents=True, exist_ok=True)
    if args.was in ("karte", "alle"):
        karte(args.prozesse)
    if args.was in ("saetze", "alle"):
        saetze(args.prozesse)
    if args.was in ("antriebe", "alle"):
        antriebe(args.prozesse, args.zwischen)
    if args.was in ("nachmessung", "alle"):
        nachmessung(args.prozesse)


if __name__ == "__main__":
    main()
