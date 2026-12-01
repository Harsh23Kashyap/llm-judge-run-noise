"""Reliability statistics for metric scores laid out as systems x articles x runs.

Reimplemented from the equations in Xiao, Zhang, Lai and Liao (EMNLP 2023) and from
standard generalizability theory (Brennan 2001). No code from the paper's repository is used.
"""
import csv

import numpy as np
from scipy import stats

DATA_REL = "private/src/MetricEval/supplementary_materials/data/MetricEval_SummEval.csv"

# (label, run 1 column, run 2 column), following the run lists in the paper's notebook.
METRICS = [
    ("CIDEr", "rerun_cider_cider", "rerun_cider2_cider"),
    ("S3-pyr", "rerun_s3_s3_pyr", "rerun_s3_2_s3_pyr"),
    ("S3-resp", "rerun_s3_s3_resp", "rerun_s3_2_s3_resp"),
    ("BLEU", "rerun_bleu_bleu", "rerun_bleu2_bleu"),
    ("ROUGE-we-1", "rerun_rouge_we_1a_rouge_we_1_f", "rerun_rouge_we_1b_rouge_we_1_f"),
    ("ROUGE-we-2", "rerun_rouge_we_2a_rouge_we_2_f", "rerun_rouge_we_2b_rouge_we_2_f"),
    ("ROUGE-we-3", "rerun_rouge_we_3a_rouge_we_3_f", "rerun_rouge_we_3b_rouge_we_3_f"),
    ("CHRF", "rerun_chrf_chrf", "rerun_chrf2_chrf"),
    ("SummaQA", "rerun_summaqa_summaqa_avg_fscore", "rerun_summaqa2_summaqa_avg_fscore"),
    ("Stats-coverage", "rerun_stats_coverage", "rerun_stats2_coverage"),
    ("Stats-density", "rerun_stats_density", "rerun_stats2_density"),
    ("Stats-compression", "rerun_stats_compression", "rerun_stats2_compression"),
    ("Stats-length", "rerun_stats_summary_length", "rerun_stats2_summary_length"),
    ("Novel uni-gram", "rerun_stats_percentage_novel_1-gram", "rerun_stats2_percentage_novel_1-gram"),
    ("Repeated uni-gram", "rerun_stats_percentage_repeated_1-gram_in_summ", "rerun_stats2_percentage_repeated_1-gram_in_summ"),
    ("Novel bi-gram", "rerun_stats_percentage_novel_2-gram", "rerun_stats2_percentage_novel_2-gram"),
    ("Repeated bi-gram", "rerun_stats_percentage_repeated_2-gram_in_summ", "rerun_stats2_percentage_repeated_2-gram_in_summ"),
    ("Novel tri-gram", "rerun_stats_percentage_novel_3-gram", "rerun_stats2_percentage_novel_3-gram"),
    ("Repeated tri-gram", "rerun_stats_percentage_repeated_3-gram_in_summ", "rerun_stats2_percentage_repeated_3-gram_in_summ"),
    ("METEOR", "rerun_meteor_meteor", "rerun_meteor2_meteor"),
    ("ROUGE-1", "rerun_rouge_rouge_1_f_score", "rerun_rouge2_rouge_1_f_score"),
    ("ROUGE-2", "rerun_rouge_rouge_2_f_score", "rerun_rouge2_rouge_2_f_score"),
    ("ROUGE-3", "rerun_rouge_rouge_3_f_score", "rerun_rouge2_rouge_3_f_score"),
    ("ROUGE-4", "rerun_rouge_rouge_4_f_score", "rerun_rouge2_rouge_4_f_score"),
    ("ROUGE-L", "rerun_rouge_rouge_l_f_score", "rerun_rouge2_rouge_l_f_score"),
    ("ROUGE-w", "rerun_rouge_rouge_w_1.2_f_score", "rerun_rouge2_rouge_w_1.2_f_score"),
    ("ROUGE-su*", "rerun_rouge_rouge_su*_f_score", "rerun_rouge2_rouge_su*_f_score"),
    ("BertScore_p", "rerun_bert_score_bert_score_precision", "rerun_bert_score2_bert_score_precision"),
    ("BertScore_r", "rerun_bert_score_bert_score_recall", "rerun_bert_score2_bert_score_recall"),
    ("BertScore_f1", "rerun_bert_score_bert_score_f1", "rerun_bert_score2_bert_score_f1"),
    ("BLANC", "rerun_blanc_blanc", "rerun_blanc2_blanc"),
    ("SUPERT", "rerun_supert_supert", "rerun_supert2_supert"),
    ("MoverScore", "rerun_mover_score_mover_score", "rerun_mover_score2_mover_score"),
    ("BARTScore", "rerun_bart_score_bart_score", "rerun_bart2_score_bart_score"),
    ("BLEURT", "rerun_bluert_bluert", "rerun_bluert2_bluert"),
    ("G-EVAL-3.5-COH", "gpt3.5_coherence", "gpt3.5_coherence2"),
    ("G-EVAL-3.5-CON", "gpt3.5_consistency", "gpt3.5_consistency2"),
    ("G-EVAL-3.5-FLU", "gpt3.5_fluency", "gpt3.5_fluency2"),
    ("G-EVAL-3.5-REL", "gpt3.5_relevance", "gpt3.5_relevance2"),
    ("G-EVAL-4-COH", "gpt4_coherence", "gpt4_coherence2"),
    ("G-EVAL-4-CON", "gpt4_consistency", "gpt4_consistency2"),
    ("G-EVAL-4-FLU", "gpt4_fluency", "gpt4_fluency2"),
    ("G-EVAL-4-REL", "gpt4_relevance", "gpt4_relevance2"),
]
GEVAL = [m[0] for m in METRICS if m[0].startswith("G-EVAL")]
AUTOMATIC = [m[0] for m in METRICS if not m[0].startswith("G-EVAL")]


def read_rows(path, columns):
    """Read only the named columns plus the article and system ids."""
    need = ["id", "model_id", *columns]
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in need if c not in reader.fieldnames]
        if missing:
            raise KeyError(f"columns not in data file: {missing}")
        return [{c: row[c] for c in need} for row in reader]


def cube(rows, systems, articles, col1, col2):
    """Scores as an array of shape (systems, articles, 2 runs); fails on any gap or duplicate."""
    s_ix = {s: k for k, s in enumerate(systems)}
    a_ix = {a: k for k, a in enumerate(articles)}
    out = np.full((len(systems), len(articles), 2), np.nan)
    for row in rows:
        if row["id"] in a_ix and row["model_id"] in s_ix:
            k, j = s_ix[row["model_id"]], a_ix[row["id"]]
            if not np.isnan(out[k, j, 0]):
                raise ValueError(f"duplicate cell {row['model_id']} {row['id']}")
            out[k, j, 0], out[k, j, 1] = float(row[col1]), float(row[col2])
    if np.isnan(out).any():
        raise ValueError(f"{int(np.isnan(out).sum())} empty cells for {col1} / {col2}")
    return out


def normalize_rank(x):
    """Inverse normal of the empirical CDF, clamped as in the paper's Appendix A.2, then standardized."""
    x = np.asarray(x, dtype=float)
    p = np.searchsorted(np.sort(x.ravel()), x, side="right") / x.size
    z = stats.norm.ppf(0.001 + 0.998 * p)
    sd = z.std(ddof=1)
    if sd == 0:
        return np.zeros_like(z)
    return (z - z.mean()) / sd


def normalize_runs(c):
    """Normalize each run of a (systems, articles, 2) array separately over all its cells."""
    return np.stack([normalize_rank(c[:, :, r]) for r in range(c.shape[2])], axis=2)


def alpha(m):
    """Coefficient alpha (Eq. 2): rows are systems (examinees), columns are articles (items)."""
    j = m.shape[1]
    total = m.sum(axis=1).var()
    return j / (j - 1) * (1 - m.var(axis=0).sum() / total)


def spearman_brown(rel, k):
    return k * rel / (1 + (k - 1) * rel)


def stability(m1, m2):
    """Pearson correlation of the system means of two runs (Section 3.1.1)."""
    return float(np.corrcoef(m1.mean(axis=1), m2.mean(axis=1))[0, 1])


def jackknife_se(fn, m):
    """Leave-one-article-out jackknife standard error of fn(m), articles on axis 1."""
    n = m.shape[1]
    reps = np.array([fn(np.delete(m, j, axis=1)) for j in range(n)])
    return float(np.sqrt((n - 1) / n * ((reps - reps.mean()) ** 2).sum()))


def mean_alpha_by_size(m, size, draws, rng):
    """Mean alpha over random article subsets of one size (Figure 3), duplicates of a subset dropped."""
    combos = {tuple(sorted(rng.choice(m.shape[1], size, replace=False))) for _ in range(draws)}
    return float(np.mean([alpha(m[:, list(c)]) for c in sorted(combos)])), len(combos)


def gstudy(x):
    """Random-effects ANOVA for a fully crossed systems x articles x runs design, one score per cell.

    Returns mean squares, degrees of freedom and variance components (negative estimates kept).
    """
    ns, ni, nr = x.shape
    m = x.mean()
    ms, mi, mr = x.mean(axis=(1, 2)), x.mean(axis=(0, 2)), x.mean(axis=(0, 1))
    msi, msr, mir = x.mean(axis=2), x.mean(axis=1), x.mean(axis=0)
    ss = {
        "s": ni * nr * ((ms - m) ** 2).sum(),
        "i": ns * nr * ((mi - m) ** 2).sum(),
        "r": ns * ni * ((mr - m) ** 2).sum(),
        "si": nr * ((msi - ms[:, None] - mi[None, :] + m) ** 2).sum(),
        "sr": ni * ((msr - ms[:, None] - mr[None, :] + m) ** 2).sum(),
        "ir": ns * ((mir - mi[:, None] - mr[None, :] + m) ** 2).sum(),
    }
    resid = (x - msi[:, :, None] - msr[:, None, :] - mir[None, :, :]
             + ms[:, None, None] + mi[None, :, None] + mr[None, None, :] - m)
    ss["e"] = (resid ** 2).sum()
    df = {"s": ns - 1, "i": ni - 1, "r": nr - 1, "si": (ns - 1) * (ni - 1), "sr": (ns - 1) * (nr - 1),
          "ir": (ni - 1) * (nr - 1), "e": (ns - 1) * (ni - 1) * (nr - 1)}
    msq = {k: ss[k] / df[k] for k in ss}
    var = {
        "e": msq["e"],
        "si": (msq["si"] - msq["e"]) / nr,
        "sr": (msq["sr"] - msq["e"]) / ni,
        "ir": (msq["ir"] - msq["e"]) / ns,
        "s": (msq["s"] - msq["si"] - msq["sr"] + msq["e"]) / (ni * nr),
        "i": (msq["i"] - msq["si"] - msq["ir"] + msq["e"]) / (ns * nr),
        "r": (msq["r"] - msq["sr"] - msq["ir"] + msq["e"]) / (ns * ni),
    }
    return {"shape": [ns, ni, nr], "ms": msq, "df": df, "var": var}


def share(theta, n):
    """System-by-run share of one run's error in an n-article system mean, theta = var_sr / var_e."""
    theta = max(theta, 0.0)
    return n * theta / (n * theta + 1)


def sr_test(g, n_ref=100, level=0.95):
    """F test of the system-by-run interaction and an exact interval for theta and share(theta, n_ref).

    Under the normal random-effects model, (MS_sr / MS_e) / (1 + ni * theta) follows F(df_sr, df_e).
    """
    ni = g["shape"][1]
    d1, d2 = g["df"]["sr"], g["df"]["e"]
    if g["ms"]["e"] <= 1e-20 * max(g["ms"]["si"], 1e-300):
        return {"F": None, "p": None, "theta": None, "theta_ci": None, "share": None, "share_ci": None,
                "df": [d1, d2], "degenerate": "runs identical after normalization"}
    f = g["ms"]["sr"] / g["ms"]["e"]
    a = (1 - level) / 2
    lo = (f / stats.f.ppf(1 - a, d1, d2) - 1) / ni
    hi = (f / stats.f.ppf(a, d1, d2) - 1) / ni
    theta = (f - 1) / ni
    return {"F": float(f), "p": float(stats.f.sf(f, d1, d2)), "df": [d1, d2], "theta": float(theta),
            "theta_ci": [float(max(lo, 0)), float(max(hi, 0))], "share": share(theta, n_ref),
            "share_ci": [share(lo, n_ref), share(hi, n_ref)], "n_ref": n_ref}


def implied_coefficients(v, n_items):
    """Stability and alpha of one run's n-article system means implied by the variance components."""
    a, b, c, e = max(v["s"], 0), max(v["si"], 0) / n_items, max(v["sr"], 0), v["e"] / n_items
    d = a + b + c + e
    return {"stability": (a + b) / d, "alpha": (a + c) / d, "stability_ceiling_one_run": a / (a + c) if a + c else None}


def phi_test(g, level=0.95):
    """Run-noise share of the article-level error, phi = var_e / (var_si + var_e), with an exact interval.

    Under the normal random-effects model, (MS_si / MS_e) / (1 + nr * rho) follows F(df_si, df_e),
    rho = var_si / var_e, and phi = 1 / (1 + rho).
    """
    nr = g["shape"][2]
    d1, d2 = g["df"]["si"], g["df"]["e"]
    if g["ms"]["e"] <= 1e-20 * max(g["ms"]["si"], 1e-300):
        return {"phi": 0.0, "phi_ci": [0.0, 0.0], "F": None, "df": [d1, d2], "degenerate": "runs identical after normalization"}
    f = g["ms"]["si"] / g["ms"]["e"]
    a = (1 - level) / 2
    rho = max((f - 1) / nr, 0.0)
    rho_lo = max((f / stats.f.ppf(1 - a, d1, d2) - 1) / nr, 0.0)
    rho_hi = max((f / stats.f.ppf(a, d1, d2) - 1) / nr, 0.0)
    return {"phi": 1 / (1 + rho), "phi_ci": [1 / (1 + rho_hi), 1 / (1 + rho_lo)], "F": float(f), "df": [d1, d2]}


def classify_phi(ci, low=0.4, high=0.6):
    """Pre-registered reading of a phi interval."""
    if ci[0] > high:
        return "supported"
    if ci[1] < low:
        return "contradicted"
    if ci[0] >= low and ci[1] <= high:
        return "tie"
    return "inconclusive"


def articles_for_target(v, target, kind="stability", runs=1, n_max=100000):
    """Smallest article count at which the implied one-judge coefficient reaches target, or None."""
    a, si, sr, e = max(v["s"], 0), max(v["si"], 0), max(v["sr"], 0), v["e"]
    for n in range(2, n_max + 1):
        if kind == "stability":
            val = (a + si / n) / (a + si / n + sr / runs + e / (n * runs))
        else:
            val = (a + sr / runs) / (a + sr / runs + si / n + e / (n * runs))
        if val >= target:
            return n
    return None
