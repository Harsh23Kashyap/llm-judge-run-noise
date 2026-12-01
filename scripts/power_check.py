"""Discriminating-power check on the 30 development articles, before the seal.

1. G-study of every metric on the development slice (n = 30 articles).
2. Exact probability of each pre-registered outcome at the evaluation cohort size (17 x 70 x 2),
   as a function of the true system-by-run share at 100 articles, from the F pivot.
3. Level of the system-by-run F test at the cohort size when the true share is zero, simulated by
   resampling development residuals within each system (keeps unequal noise across systems).
"""
import json
import sys

import numpy as np
from scipy import stats

from common import integrity, path, write_json_once
import reliability as rel

N_EVAL = 70
SEED = 20261203
REPS = 4000
SHARES = [0, .1, .2, .3, .4, .5, .6, .7, .8, .9, .95]


def outcome_probs(theta, ns, ni, n_ref=100, level=.95, h1=.5, tie=.2):
    """P(lower share bound > h1), P(upper share bound < tie), P(F significant at .05) for a true theta."""
    d1, d2 = ns - 1, (ns - 1) * (ni - 1)
    a = (1 - level) / 2
    hi_q, lo_q = stats.f.ppf(1 - a, d1, d2), stats.f.ppf(a, d1, d2)
    th_h1 = h1 / (n_ref * (1 - h1))
    th_tie = tie / (n_ref * (1 - tie))
    scale = 1 + ni * theta
    # share_lo > h1  <=>  F_obs > hi_q * (1 + ni * th_h1); F_obs = scale * F(d1, d2)
    p_h1 = stats.f.sf(hi_q * (1 + ni * th_h1) / scale, d1, d2)
    p_tie = stats.f.cdf(lo_q * (1 + ni * th_tie) / scale, d1, d2)
    p_sig = stats.f.sf(stats.f.ppf(.95, d1, d2) / scale, d1, d2)
    return {"p_h1_supported": float(p_h1), "p_tie_shown": float(p_tie), "p_F_significant": float(p_sig)}


def h0_level(z, rng, ni, reps):
    """Rejection rate of the F test at .05 under no system-by-run effect, cohort size ni."""
    d = z[:, :, 1] - z[:, :, 0]
    resid = d - d.mean(axis=1, keepdims=True) - d.mean(axis=0, keepdims=True) + d.mean()
    ns = d.shape[0]
    crit = stats.f.ppf(.95, ns - 1, (ns - 1) * (ni - 1))
    hits = 0
    for _ in range(reps):
        sim = np.stack([rng.choice(resid[s], ni, replace=True) for s in range(ns)])
        x = np.stack([np.zeros_like(sim), sim], axis=2)
        g = rel.gstudy(x)
        hits += g["ms"]["sr"] / g["ms"]["e"] > crit
    return hits / reps


def main(out_rel):
    split = json.load(open(path("results/split.json")))
    if integrity.sha256_file(path(rel.DATA_REL)) != split["data_sha256"]:
        sys.exit("data file hash differs from results/split.json")
    dev, systems = split["development"], split["systems"]
    cols = sorted({c for _, c1, c2 in rel.METRICS for c in (c1, c2)})
    rows = [r for r in rel.read_rows(path(rel.DATA_REL), cols) if r["id"] in set(dev)]
    ns = len(systems)
    rng = np.random.default_rng(SEED)
    out = {"n_dev": len(dev), "n_eval": N_EVAL, "dev_gstudy": {}, "h0_level_at_cohort": {}}
    for name, c1, c2 in rel.METRICS:
        z = rel.normalize_runs(rel.cube(rows, systems, dev, c1, c2))
        g = rel.gstudy(z)
        t = rel.sr_test(g)
        out["dev_gstudy"][name] = {"var": g["var"], "test": t, "implied_100": rel.implied_coefficients(g["var"], 100)
                                   if g["ms"]["e"] > 0 else None}
        if name in rel.GEVAL:
            out["h0_level_at_cohort"][name] = h0_level(z, rng, N_EVAL, REPS)
    table = []
    for s in SHARES:
        theta = s / (100 * (1 - s))
        table.append({"true_share_100": s, "theta": theta, **outcome_probs(theta, ns, N_EVAL)})
    out["outcome_probabilities_by_true_share"] = table
    out["outcome_probabilities_at_dev_estimate"] = {
        n: outcome_probs(max(out["dev_gstudy"][n]["test"]["theta"], 0), ns, N_EVAL) for n in rel.GEVAL}
    write_json_once(out_rel, out)
    print("true share -> P(H1 shown), P(tie shown), P(F sig):")
    for r in table:
        print(f"  {r['true_share_100']:.2f}: {r['p_h1_supported']:.3f} {r['p_tie_shown']:.3f} {r['p_F_significant']:.3f}")
    for n in rel.GEVAL:
        t = out["dev_gstudy"][n]["test"]
        print(f"{n}: dev F {t['F']:.2f} p {t['p']:.2g} share100 {t['share']:.2f} CI [{t['share_ci'][0]:.2f}, {t['share_ci'][1]:.2f}]"
              f"; H0 level at cohort {out['h0_level_at_cohort'][n]:.3f}")
    ident = [n for n in rel.AUTOMATIC if out["dev_gstudy"][n]["test"].get("degenerate")]
    print(f"automatic columns with identical runs on dev: {len(ident)} of {len(rel.AUTOMATIC)}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/power/power-check.json")
