"""Revised design, before the seal: probability of each reading of the phi interval at the cohort size.

Exact under the normal random-effects model: F_obs = (1 + nr * rho) * F(df_si, df_e), rho = (1 - phi) / phi.
"""
import json
import sys

from scipy import stats

from common import path, write_json_once
import reliability as rel

NS, NI, NR = 17, 70, 2
PHIS = [.3, .4, .45, .5, .55, .6, .65, .7, .75, .8, .84, .9]


def probs(phi, low=.4, high=.6, level=.95):
    d1, d2 = (NS - 1) * (NI - 1), (NS - 1) * (NI - 1) * (NR - 1)
    a = (1 - level) / 2
    q_hi, q_lo = stats.f.ppf(1 - a, d1, d2), stats.f.ppf(a, d1, d2)
    scale = 1 + NR * (1 - phi) / phi
    f_at = lambda p, q: q * (1 + NR * (1 - p) / p)  # F_obs at which the bound computed with quantile q equals p
    # phi_lo > high  <=> rho_hi < (1-high)/high <=> F_obs < q_lo * (1 + NR * rho_at_high)
    p_sup = stats.f.cdf(f_at(high, q_lo) / scale, d1, d2)
    p_con = stats.f.sf(f_at(low, q_hi) / scale, d1, d2)
    p_tie = max(stats.f.cdf(f_at(low, q_lo) / scale, d1, d2) - stats.f.cdf(f_at(high, q_hi) / scale, d1, d2), 0.0)
    return {"phi_true": phi, "p_supported": float(p_sup), "p_contradicted": float(p_con), "p_tie": float(p_tie),
            "expected_ci": rel.phi_test({"shape": [NS, NI, NR], "df": {"si": d1, "e": d2},
                                         "ms": {"si": scale, "e": 1.0}})["phi_ci"]}


def main(out_rel):
    dev = json.load(open(path("results/power/power-check.json")))["dev_gstudy"]
    table = [probs(p) for p in PHIS]
    at_dev = {}
    for n in rel.GEVAL + ["BLANC"]:
        v = dev[n]["var"]
        phi = v["e"] / (max(v["si"], 0) + v["e"])
        at_dev[n] = {"dev_phi": phi, **probs(phi)}
    write_json_once(out_rel, {"cohort": [NS, NI, NR], "rule": "supported if CI low > .6; contradicted if CI high < .4; tie if CI within [.4, .6]",
                              "by_true_phi": table, "at_dev_estimate": at_dev})
    for r in table:
        print(f"phi {r['phi_true']:.2f}: P(sup) {r['p_supported']:.3f} P(con) {r['p_contradicted']:.3f} P(tie) {r['p_tie']:.3f} "
              f"CI at truth [{r['expected_ci'][0]:.3f}, {r['expected_ci'][1]:.3f}]")
    for n, r in at_dev.items():
        print(f"{n}: dev phi {r['dev_phi']:.3f} -> P(sup) {r['p_supported']:.3f} P(con) {r['p_contradicted']:.3f} P(tie) {r['p_tie']:.3f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/power/power-check-phi.json")
