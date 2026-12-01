"""Synthetic checks of the estimators; no real scores are read."""
import numpy as np
import pytest

import reliability as rel


def simulate(rng, ns, ni, nr, v):
    sd = {k: np.sqrt(x) for k, x in v.items()}
    x = (rng.normal(0, sd["s"], (ns, 1, 1)) + rng.normal(0, sd["i"], (1, ni, 1)) + rng.normal(0, sd["r"], (1, 1, nr))
         + rng.normal(0, sd["si"], (ns, ni, 1)) + rng.normal(0, sd["sr"], (ns, 1, nr)) + rng.normal(0, sd["ir"], (1, ni, nr))
         + rng.normal(0, sd["e"], (ns, ni, nr)))
    return x


def test_alpha_matches_hand_computation():
    m = np.array([[1.0, 2.0, 2.0], [2.0, 3.0, 4.0], [4.0, 4.0, 5.0], [3.0, 5.0, 5.0]])
    k = m.shape[1]
    totals = m.sum(axis=1)
    var = lambda v: sum((t - sum(v) / len(v)) ** 2 for t in v) / len(v)
    expected = k / (k - 1) * (1 - sum(var(list(m[:, j])) for j in range(k)) / var(list(totals)))
    assert rel.alpha(m) == pytest.approx(expected, rel=1e-12)


def test_spearman_brown_round_trip():
    a = rel.spearman_brown(.8, 0.3)
    assert rel.spearman_brown(a, 1 / 0.3) == pytest.approx(.8)


def test_normalize_rank_is_standardized_and_monotone():
    x = np.array([[3.0, 1.0, 2.0], [2.0, 5.0, 4.0]])
    z = rel.normalize_rank(x)
    assert z.mean() == pytest.approx(0, abs=1e-12)
    assert z.std(ddof=1) == pytest.approx(1)
    order = np.argsort(x.ravel())
    assert np.all(np.diff(z.ravel()[order]) >= 0)
    assert z[0, 2] == z[1, 0]


def test_gstudy_recovers_known_components():
    v = {"s": .3, "i": .2, "r": .05, "si": .4, "sr": .1, "ir": .05, "e": .6}
    g = rel.gstudy(simulate(np.random.default_rng(1), 150, 300, 2, v))
    for k in ("si", "e", "ir"):
        assert g["var"][k] == pytest.approx(v[k], rel=.1)
    assert g["var"]["s"] == pytest.approx(v["s"], rel=.35)
    assert g["var"]["sr"] == pytest.approx(v["sr"], rel=.35)


def test_phi_interval_covers_truth_at_cohort_size():
    v = {"s": .1, "i": .2, "r": 0, "si": .5, "sr": 0, "ir": .02, "e": .5}
    t = rel.phi_test(rel.gstudy(simulate(np.random.default_rng(2), 17, 70, 2, v)))
    assert t["phi_ci"][0] <= .5 <= t["phi_ci"][1]
    assert t["phi_ci"][1] - t["phi_ci"][0] < .12


def test_sr_test_without_interaction_and_with_strong_interaction():
    null = {"s": .1, "i": .2, "r": 0, "si": .3, "sr": 0, "ir": .02, "e": .6}
    t0 = rel.sr_test(rel.gstudy(simulate(np.random.default_rng(3), 17, 70, 2, null)))
    assert t0["theta_ci"][0] == 0 and t0["p"] > .01
    strong = dict(null, sr=.6 * .09)
    t1 = rel.sr_test(rel.gstudy(simulate(np.random.default_rng(4), 17, 70, 2, strong)))
    assert t1["p"] < .001 and t1["share_ci"][0] > .5


def test_identical_runs_are_flagged():
    base = np.random.default_rng(5).normal(size=(17, 70))
    g = rel.gstudy(np.stack([base, base], axis=2))
    assert rel.phi_test(g).get("degenerate")
    assert rel.sr_test(g).get("degenerate")


@pytest.mark.parametrize("ci,reading", [([.61, .7], "supported"), ([.2, .39], "contradicted"), ([.4, .6], "tie"),
                                        ([.55, .65], "inconclusive"), ([.35, .45], "inconclusive")])
def test_classify_phi(ci, reading):
    assert rel.classify_phi(ci) == reading


def test_stability_minus_alpha_identity():
    v = {"s": .2, "si": .5, "sr": .01, "e": .7}
    n = 100
    c = rel.implied_coefficients(v, n)
    d = v["s"] + v["si"] / n + v["sr"] + v["e"] / n
    assert c["stability"] - c["alpha"] == pytest.approx((v["si"] / n - v["sr"]) / d)


def test_articles_for_target_crosses_once():
    v = {"s": .06, "si": .14, "sr": 0, "e": .76}
    n = rel.articles_for_target(v, .9, "stability", 1)
    assert n is not None
    f = lambda k: (v["s"] + v["si"] / k) / (v["s"] + v["si"] / k + v["e"] / k)
    assert f(n) >= .9 > f(n - 1)
    assert rel.articles_for_target(dict(v, sr=.05), .99, "stability", 1, n_max=5000) is None
