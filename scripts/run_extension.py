"""Sealed extension run on the 70 evaluation articles (PROTOCOL.md). Usage: run_extension.py <run-name>

Refuses to start unless every sealed file matches results/freeze.json, and refuses to reuse a run folder.
"""
import json
import os
import sys
import time
import traceback

import numpy as np
from scipy import stats

from common import PKG, integrity, path
import reliability as rel

SEED_BOOT = 20261204
SEED_CONTROL = 20261205
N_BOOT = 2000
PRIMARY = "G-EVAL-3.5-CON"
BOOT_SET = rel.GEVAL + ["BLANC"]


def check_seal_or_exit(pkg):
    seal = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(seal):
        sys.exit("no seal: results/freeze.json is missing")
    changed = integrity.check_seal(pkg)
    if changed:
        sys.exit(f"seal check failed: {changed}")


def make_run_dir(pkg, name):
    d = os.path.join(pkg, "results", "extension", name)
    os.makedirs(d, exist_ok=False)
    return d


def _plain(o):
    return o.item() if hasattr(o, "item") else str(o)


def write_once(p, obj):
    with integrity.open_new(p) as f:
        json.dump(obj, f, indent=1, sort_keys=True, default=_plain)
        f.write("\n")


def kendall_runs(c):
    m1, m2 = c[:, :, 0].mean(axis=1), c[:, :, 1].mean(axis=1)
    tau = stats.kendalltau(m1, m2).statistic
    ns = len(m1)
    disc = sum(1 for a in range(ns) for b in range(a + 1, ns) if (m1[a] - m1[b]) * (m2[a] - m2[b]) < 0)
    return float(tau), disc, ns * (ns - 1) // 2


def analyse(c):
    """All per-metric quantities on one (systems, articles, 2) array of normalized scores."""
    ni = c.shape[1]
    g = rel.gstudy(c)
    out = {"var": g["var"], "ms": g["ms"], "df": g["df"], "phi": rel.phi_test(g), "sr": rel.sr_test(g),
           "stability": rel.stability(c[:, :, 0], c[:, :, 1]),
           "alpha_run2": float(rel.alpha(c[:, :, 1])), "alpha_run1": float(rel.alpha(c[:, :, 0])),
           "alpha_two_run_mean": float(rel.alpha(c.mean(axis=2)))}
    out["alpha_run2_projected_100"] = float(rel.spearman_brown(out["alpha_run2"], 100 / ni))
    tau, disc, pairs = kendall_runs(c)
    out["run_rank_agreement"] = {"kendall_tau": tau, "discordant_pairs": disc, "pairs": pairs}
    if g["ms"]["e"] > 1e-20 * max(g["ms"]["si"], 1e-300):
        out["implied_70"] = rel.implied_coefficients(g["var"], ni)
        out["implied_100"] = rel.implied_coefficients(g["var"], 100)
        out["dstudy"] = {f"{kind}_{runs}run": rel.articles_for_target(g["var"], .9, kind, runs)
                         for kind in ("stability", "alpha") for runs in (1, 2)}
    return out


def bootstrap_phi(cubes, rng):
    ni = next(iter(cubes.values())).shape[1]
    draws = {n: [] for n in cubes}
    for _ in range(N_BOOT):
        idx = rng.integers(0, ni, ni)
        for n, c in cubes.items():
            draws[n].append(rel.phi_test(rel.gstudy(c[:, idx, :]))["phi"])
    res = {n: {"mean": float(np.mean(v)), "ci95": [float(np.quantile(v, .025)), float(np.quantile(v, .975))]}
           for n, v in draws.items()}
    for d in ("COH", "CON", "FLU", "REL"):
        diff = np.array(draws[f"G-EVAL-3.5-{d}"]) - np.array(draws[f"G-EVAL-4-{d}"])
        res[f"diff_3.5_minus_4_{d}"] = {"mean": float(diff.mean()), "ci95": [float(np.quantile(diff, .025)), float(np.quantile(diff, .975))]}
    return res


def controls(z, raw, rng):
    """Negative control: columns with identical raw runs give a zero residual.
    Positive controls: noise and a system-by-run shift injected into ROUGE-1 are recovered (99.9% intervals).
    """
    ident = [n for n in rel.AUTOMATIC if np.array_equal(raw[n][:, :, 0], raw[n][:, :, 1])]
    zero_resid = [n for n in ident if rel.gstudy(z[n])["ms"]["e"] <= 1e-20 * rel.gstudy(z[n])["ms"]["si"]]
    out = {"identical_raw_runs": ident, "negative_pass": len(ident) > 0 and zero_resid == ident}
    base = z["ROUGE-1"][:, :, 0]
    ns, ni = base.shape
    v = rel.gstudy(np.stack([base, base], axis=2))["ms"]["si"] / 2
    e1, e2 = rng.normal(0, np.sqrt(v), (ns, ni)), rng.normal(0, np.sqrt(v), (ns, ni))
    t = rel.phi_test(rel.gstudy(np.stack([base + e1, base + e2], axis=2)), level=.999)
    out["injected_noise"] = {"phi_true": .5, "estimate": t["phi"], "ci999": t["phi_ci"],
                             "pass": t["phi_ci"][0] <= .5 <= t["phi_ci"][1]}
    share_true = .9
    theta = share_true / (100 * (1 - share_true))
    shift = rng.normal(0, np.sqrt(2 * theta * v), (ns, 1))
    s = rel.sr_test(rel.gstudy(np.stack([base + e1, base + e2 + shift], axis=2)), level=.999)
    out["injected_shift"] = {"share_true_100": share_true, "estimate": s["share"], "ci999": s["share_ci"], "p": s["p"],
                             "pass": s["share_ci"][0] <= share_true <= s["share_ci"][1] and s["p"] < .001}
    out["pass"] = out["negative_pass"] and out["injected_noise"]["pass"] and out["injected_shift"]["pass"]
    return out


def main(name):
    check_seal_or_exit(PKG)
    run_dir = make_run_dir(PKG, name)
    progress = os.path.join(run_dir, "progress.jsonl")
    log = lambda step, **kw: integrity.append_progress(progress, {"t": time.strftime("%Y-%m-%dT%H:%M:%S"), "step": step, **kw})
    try:
        split = json.load(open(path("results/split.json")))
        if integrity.sha256_file(path(rel.DATA_REL)) != split["data_sha256"]:
            raise RuntimeError("data file hash differs from results/split.json")
        cohort, systems = split["evaluation"], split["systems"]
        cols = sorted({c for _, c1, c2 in rel.METRICS for c in (c1, c2)})
        rows = [r for r in rel.read_rows(path(rel.DATA_REL), cols) if r["id"] in set(cohort)]
        raw = {n: rel.cube(rows, systems, cohort, c1, c2) for n, c1, c2 in rel.METRICS}
        for judge in ("3.5", "4"):
            raw[f"G-EVAL-{judge}-AVG"] = np.mean([raw[f"G-EVAL-{judge}-{d}"] for d in ("COH", "CON", "FLU", "REL")], axis=0)
        z = {n: rel.normalize_runs(c) for n, c in raw.items()}
        log("loaded", articles=len(cohort), systems=len(systems), metrics=len(z))
        per_metric = {n: analyse(c) for n, c in z.items()}
        raw_phi = {n: rel.phi_test(rel.gstudy(raw[n])) for n in BOOT_SET}
        log("analysed")
        boot = bootstrap_phi({n: z[n] for n in BOOT_SET}, np.random.default_rng(SEED_BOOT))
        log("bootstrap", draws=N_BOOT)
        ctl = controls(z, raw, np.random.default_rng(SEED_CONTROL))
        log("controls", passed=ctl["pass"])
        prim = per_metric[PRIMARY]["phi"]
        reading = rel.classify_phi(prim["phi_ci"]) if ctl["pass"] else "not interpreted: a control failed"
        result = {"primary": {"metric": PRIMARY, "phi": prim["phi"], "phi_ci": prim["phi_ci"], "reading": reading,
                              "rule": "supported if CI low > .6; contradicted if CI high < .4; tie if CI within [.4, .6]; else inconclusive"},
                  "secondary_phi_readings": {n: rel.classify_phi(per_metric[n]["phi"]["phi_ci"]) for n in BOOT_SET},
                  "per_metric": per_metric, "raw_score_phi": raw_phi, "bootstrap": boot, "controls": ctl,
                  "cohort": {"articles": len(cohort), "systems": len(systems), "runs": 2},
                  "versions": {"python": sys.version.split()[0], "numpy": np.__version__, "scipy": __import__("scipy").__version__}}
        out = os.path.join(run_dir, "extension-results.json")
        write_once(out, result)
        log("done", reading=reading)
        write_once(path("results/extension-run.json"), {
            "ran": True, "exit_code": 0, "run": name, "finished": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "outputs": [os.path.relpath(out, PKG), os.path.relpath(progress, PKG)]})
        print(f"primary {PRIMARY}: phi {prim['phi']:.3f} CI [{prim['phi_ci'][0]:.3f}, {prim['phi_ci'][1]:.3f}] -> {reading}")
        return 0
    except Exception:
        tb = traceback.format_exc()
        write_once(os.path.join(run_dir, "FAILED.json"), {"traceback": tb})
        log("failed")
        print(tb, file=sys.stderr)
        return 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: run_extension.py <run-name>")
    sys.exit(main(sys.argv[1]))
