"""Independent validation of the sealed extension run of study-011.

Recomputes the numbers in an extension-results.json from the MetricEval CSV, results/split.json,
PROTOCOL.md and the paper's notebook definitions (normalize2, coeff.alpha, stability). It imports
nothing from src/ or scripts/. Usage, from the package folder:

    environment/.venv/bin/python -B validate/validate_extension.py --out results/extension-validation.json
"""
import argparse
import copy
import csv
import datetime
import gzip
import hashlib
import json
import math
import os
import re
import sys

import numpy as np
import scipy
from scipy import special

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = "private/src/MetricEval/supplementary_materials/data/MetricEval_SummEval.csv"
NOTEBOOK = "private/src/MetricEval/supplementary_materials/MetricEval_CaseStudy.Rmd"
COLNAMES = "private/src/MetricEval/supplementary_materials/data/col_names.csv"
SPLIT = "results/split.json"
FREEZE = "results/freeze.json"
DEFAULT_RESULTS = "results/extension/run-1/extension-results.json"
DEFAULT_RECEIPT = "results/extension/receipt-run-1.json.gz"
POWER_PHI = "results/power/power-check-phi.json"

TOL = 1e-9
PRIMARY = "G-EVAL-3.5-CON"
DIMS = ["COH", "CON", "FLU", "REL"]
GEVAL = [f"G-EVAL-{j}-{d}" for j in ("3.5", "4") for d in DIMS]
READ_COLUMNS = GEVAL + ["BLANC"]
N_REF = 100
TARGET = 0.9
SEED_SPLIT, SEED_BOOT, SEED_CONTROLS = 20261201, 20261204, 20261205
BOOT_DRAWS = 2000
DEGENERATE = "runs identical after normalization"
# The paper's col_names.csv spells this metric BLUERT; the results use BLEURT.
RENAME = {"BLUERT": "BLEURT"}
CHECKED_ELSEWHERE = ("bootstrap", "controls.injected_noise", "controls.injected_shift", "versions", "primary.rule")


def sha256(rel):
    h = hashlib.sha256()
    with open(os.path.join(PKG, rel), "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_json(rel):
    with open(os.path.join(PKG, rel), encoding="utf-8") as f:
        return json.load(f)


def notebook_columns():
    """(name, run-1 column, run-2 column) for the 43 machine columns in the paper's notebook."""
    with open(os.path.join(PKG, NOTEBOOK), encoding="utf-8") as f:
        text = f.read()
    lists = []
    for var in ("main_dataset.metric1_human", "main_dataset.metric1_human_rerun"):
        body = re.search(re.escape(var) + r"\s*=\s*main_dataset\[,c\((.*?)\)\]", text, re.S).group(1)
        kept = [ln for ln in body.splitlines() if not ln.strip().startswith("#")]
        lists.append(re.findall(r'"([^"]+)"', "\n".join(kept)))
    with open(os.path.join(PKG, COLNAMES), encoding="utf-8") as f:
        names = [row[1].strip() for row in csv.reader(f) if row]
    run1, run2 = lists
    if run1[0] != "model_id" or run2[0] != "model_id" or len(run1) != len(run2) or len(run1) - 1 != len(names):
        raise ValueError("notebook column lists do not line up with col_names.csv")
    cols = []
    for name, c1, c2 in zip(names, run1[1:], run2[1:]):
        if name.startswith("Expert-"):
            continue
        cols.append((RENAME.get(name, name), c1, c2))
    return cols


def r_name(header):
    """R read.csv's check.names: characters outside letters, digits, '.' and '_' become '.'."""
    name = re.sub(r"[^A-Za-z0-9._]", ".", header)
    return "X" + name if re.match(r"[0-9]|\.[0-9]", name) else name


def load_table(cols):
    """(model_id, article id) -> {notebook column name: float} for every column the analysis reads."""
    used = sorted({c for _, c1, c2 in cols for c in (c1, c2)})
    table, problems, n_rows = {}, [], 0
    with open(os.path.join(PKG, DATA), newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        header = {r_name(h): h for h in reader.fieldnames}
        if len(header) != len(reader.fieldnames):
            problems.append("CSV header names collide after R name conversion")
        for row in reader:
            n_rows += 1
            key = (row["model_id"], row["id"])
            if key in table:
                problems.append(f"duplicate row {key}")
            vals = {}
            for c in used:
                try:
                    vals[c] = float(row[header[c]])
                except (KeyError, TypeError, ValueError):
                    problems.append(f"{key} {c}: {row.get(header.get(c, c))!r}")
                    vals[c] = math.nan
            table[key] = vals
    return table, used, n_rows, problems


def with_avg(cols):
    out = list(cols)
    lookup = {name: (c1, c2) for name, c1, c2 in cols}
    for judge in ("3.5", "4"):
        parts = [lookup[f"G-EVAL-{judge}-{d}"] for d in DIMS]
        out.append((f"G-EVAL-{judge}-AVG", [p[0] for p in parts], [p[1] for p in parts]))
    return out


def raw_cube(table, systems, articles, c1, c2):
    x = np.empty((len(systems), len(articles), 2))
    for a, s in enumerate(systems):
        for b, art in enumerate(articles):
            vals = table[(s, art)]
            for r, c in enumerate((c1, c2)):
                x[a, b, r] = np.mean([vals[k] for k in c]) if isinstance(c, list) else vals[c]
    return x


def normalize2(x):
    """The notebook's normalize2: scale(qnorm(.001 + .998 * mean(x <= y))), R's scale using the n - 1 SD."""
    flat = x.ravel()
    p = np.searchsorted(np.sort(flat), flat, side="right") / flat.size
    z = special.ndtri(0.001 + 0.998 * p)
    return ((z - z.mean()) / z.std(ddof=1)).reshape(x.shape)


def normalize_runs(x):
    return np.stack([normalize2(x[:, :, r]) for r in range(x.shape[2])], axis=2)


def gstudy(x):
    """Random-effects ANOVA of a fully crossed systems x articles x runs table, one score per cell."""
    ns, ni, nr = x.shape
    g = x.mean()
    m_s, m_i, m_r = x.mean(axis=(1, 2)), x.mean(axis=(0, 2)), x.mean(axis=(0, 1))
    m_si, m_sr, m_ir = x.mean(axis=2), x.mean(axis=1), x.mean(axis=0)
    ss = {
        "s": ni * nr * ((m_s - g) ** 2).sum(),
        "i": ns * nr * ((m_i - g) ** 2).sum(),
        "r": ns * ni * ((m_r - g) ** 2).sum(),
        "si": nr * ((m_si - m_s[:, None] - m_i[None, :] + g) ** 2).sum(),
        "sr": ni * ((m_sr - m_s[:, None] - m_r[None, :] + g) ** 2).sum(),
        "ir": ns * ((m_ir - m_i[:, None] - m_r[None, :] + g) ** 2).sum(),
    }
    resid = (x - m_si[:, :, None] - m_sr[:, None, :] - m_ir[None, :, :]
             + m_s[:, None, None] + m_i[None, :, None] + m_r[None, None, :] - g)
    ss["e"] = (resid ** 2).sum()
    df = {"s": ns - 1, "i": ni - 1, "r": nr - 1, "si": (ns - 1) * (ni - 1), "sr": (ns - 1) * (nr - 1),
          "ir": (ni - 1) * (nr - 1), "e": (ns - 1) * (ni - 1) * (nr - 1)}
    ms = {k: float(ss[k] / df[k]) for k in ss}
    var = {
        "e": ms["e"],
        "si": (ms["si"] - ms["e"]) / nr,
        "sr": (ms["sr"] - ms["e"]) / ni,
        "ir": (ms["ir"] - ms["e"]) / ns,
        "s": (ms["s"] - ms["si"] - ms["sr"] + ms["e"]) / (ni * nr),
        "i": (ms["i"] - ms["si"] - ms["ir"] + ms["e"]) / (ns * nr),
        "r": (ms["r"] - ms["sr"] - ms["ir"] + ms["e"]) / (ns * ni),
    }
    return df, ms, var


def double_center(z):
    return z - z.mean(axis=-1, keepdims=True) - z.mean(axis=-2, keepdims=True) + z.mean(axis=(-2, -1), keepdims=True)


def ms_si_e_two_runs(x):
    """MS_si and MS_e from the run mean and run difference tables; exact when there are two runs."""
    ns, ni = x.shape[-3], x.shape[-2]
    m = x.mean(axis=-1)
    d = x[..., 0] - x[..., 1]
    df = (ns - 1) * (ni - 1)
    return 2 * (double_center(m) ** 2).sum(axis=(-2, -1)) / df, (double_center(d) ** 2).sum(axis=(-2, -1)) / 2 / df


def f_ppf(q, d1, d2):
    b = special.betaincinv(d1 / 2, d2 / 2, q)
    return float(d2 * b / (d1 * (1 - b)))


def f_sf(x, d1, d2):
    return float(special.betainc(d2 / 2, d1 / 2, d2 / (d2 + d1 * x)))


def phi_point(var):
    return var["e"] / (max(var["si"], 0.0) + var["e"])


def phi_interval_from_f(f, d1, d2, n_runs, level):
    a = (1 - level) / 2
    rho_low = max((f / f_ppf(1 - a, d1, d2) - 1) / n_runs, 0.0)
    rho_high = max((f / f_ppf(a, d1, d2) - 1) / n_runs, 0.0)
    return [1 / (1 + rho_high), 1 / (1 + rho_low)]


def phi_block(df, ms, var, level=0.95):
    f = ms["si"] / ms["e"]
    return {"F": f, "df": [df["si"], df["e"]], "phi": phi_point(var),
            "phi_ci": phi_interval_from_f(f, df["si"], df["e"], 2, level)}


def share_from_theta(theta):
    return theta / (theta + 1 / N_REF)


def sr_interval_from_f(f, d1, d2, n_articles, level):
    a = (1 - level) / 2
    lo = max((f / f_ppf(1 - a, d1, d2) - 1) / n_articles, 0.0)
    hi = max((f / f_ppf(a, d1, d2) - 1) / n_articles, 0.0)
    return [lo, hi]


def sr_block(df, ms, var, n_articles, level=0.95):
    f = ms["sr"] / ms["e"]
    # Convention found in the results: theta is recorded untruncated; only the share is truncated at zero.
    theta = var["sr"] / var["e"]
    theta_ci = sr_interval_from_f(f, df["sr"], df["e"], n_articles, level)
    return {"F": f, "df": [df["sr"], df["e"]], "n_ref": N_REF, "p": f_sf(f, df["sr"], df["e"]),
            "share": share_from_theta(max(theta, 0.0)), "share_ci": [share_from_theta(t) for t in theta_ci],
            "theta": theta, "theta_ci": theta_ci}


def reading(ci):
    lo, hi = ci
    if lo > 0.6:
        return "supported"
    if hi < 0.4:
        return "contradicted"
    if lo >= 0.4 and hi <= 0.6:
        return "tie"
    return "inconclusive"


def coeff_alpha(resp):
    """The notebook's coeff.alpha: rows are systems (examinees), columns are articles (items)."""
    k = resp.shape[1]
    return float(k / (k - 1) * (1 - resp.var(axis=0).sum() / resp.sum(axis=1).var()))


def spearman_brown(a, factor):
    return factor * a / (1 + (factor - 1) * a)


def implied(var, n):
    vs, vsr, vsi, ve = (max(var[k], 0.0) for k in ("s", "sr", "si", "e"))
    den = vs + vsr + (vsi + ve) / n
    return {"alpha": (vs + vsr) / den, "stability": (vs + vsi / n) / den, "stability_ceiling_one_run": vs / (vs + vsr)}


def articles_needed(var, target=TARGET, floor=2):
    """Smallest number of articles reaching the target; the results never report fewer than `floor`."""
    vs, vsr, vsi, ve = (max(var[k], 0.0) for k in ("s", "sr", "si", "e"))
    out = {}
    for k in (1, 2):
        true, err = vs + vsr / k, vsi + ve / k
        out[f"alpha_{k}run"] = max(floor, math.ceil(target * err / ((1 - target) * true))) if true > 0 else None
        num = (1 - target) * vs - target * vsr / k
        req = target * (vsi + ve / k) - vsi
        out[f"stability_{k}run"] = max(floor, math.ceil(req / num)) if num > 0 else None
    return out


def rank_agreement(a, b):
    n = len(a)
    conc = disc = tie_a = tie_b = 0
    for i in range(n):
        for j in range(i + 1, n):
            da, db = a[i] - a[j], b[i] - b[j]
            tie_a += da == 0
            tie_b += db == 0
            if da * db > 0:
                conc += 1
            elif da * db < 0:
                disc += 1
    pairs = n * (n - 1) // 2
    return {"discordant_pairs": disc, "kendall_tau": (conc - disc) / math.sqrt((pairs - tie_a) * (pairs - tie_b)),
            "pairs": pairs}


def analyse_column(z, with_dstudy):
    ns, ni, _ = z.shape
    df, ms, var = gstudy(z)
    degenerate = bool(np.array_equal(z[:, :, 0], z[:, :, 1]))
    if degenerate:
        phi = {"F": None, "degenerate": DEGENERATE, "df": [df["si"], df["e"]], "phi": 0.0, "phi_ci": [0.0, 0.0]}
        sr = {"F": None, "degenerate": DEGENERATE, "df": [df["sr"], df["e"]], "p": None, "share": None,
              "share_ci": None, "theta": None, "theta_ci": None}
    else:
        phi, sr = phi_block(df, ms, var), sr_block(df, ms, var, ni)
    means = z.mean(axis=1)
    out = {
        "df": df, "ms": ms, "var": var, "phi": phi, "sr": sr,
        "stability": float(np.corrcoef(means[:, 0], means[:, 1])[0, 1]),
        "alpha_run1": coeff_alpha(z[:, :, 0]), "alpha_run2": coeff_alpha(z[:, :, 1]),
        "alpha_two_run_mean": coeff_alpha(z.mean(axis=2)),
        "run_rank_agreement": rank_agreement(means[:, 0], means[:, 1]),
    }
    out["alpha_run2_projected_100"] = spearman_brown(out["alpha_run2"], N_REF / ni)
    if with_dstudy:
        out["implied_70"] = implied(var, ni)
        out["implied_100"] = implied(var, N_REF)
        out["dstudy"] = articles_needed(var)
    return out, degenerate


def compare(reported, mine, path, problems, counter):
    if isinstance(reported, dict):
        if not isinstance(mine, dict):
            problems.append(f"{path}: expected an object")
            return
        for k, v in reported.items():
            sub = f"{path}.{k}" if path else k
            if sub.startswith(CHECKED_ELSEWHERE):
                continue
            if k not in mine:
                problems.append(f"{sub}: reported but not recomputed")
                continue
            compare(v, mine[k], sub, problems, counter)
        for k in mine:
            sub = f"{path}.{k}" if path else k
            if k not in reported and not sub.startswith(CHECKED_ELSEWHERE):
                problems.append(f"{sub}: recomputed but missing from the results")
        return
    if isinstance(reported, list):
        if not isinstance(mine, list) or len(mine) != len(reported):
            problems.append(f"{path}: list differs ({reported!r} against {mine!r})")
            return
        for n, (a, b) in enumerate(zip(reported, mine)):
            compare(a, b, f"{path}[{n}]", problems, counter)
        return
    counter["leaves"] += 1
    if isinstance(reported, bool) or isinstance(mine, bool) or reported is None or mine is None or isinstance(reported, str):
        if reported != mine:
            problems.append(f"{path}: {reported!r} against {mine!r}")
        return
    diff = abs(float(reported) - float(mine))
    counter["max_abs_diff"] = max(counter["max_abs_diff"], diff)
    if not diff <= TOL:
        problems.append(f"{path}: {reported!r} against {mine!r} (diff {diff:.3g})")


def bootstrap_phi(cubes, n_articles, rng):
    idx = rng.integers(0, n_articles, size=(BOOT_DRAWS, n_articles))
    draws = {}
    for name, z in cubes.items():
        out = []
        for start in range(0, BOOT_DRAWS, 250):
            x = np.moveaxis(z[:, idx[start:start + 250], :], 1, 0)
            ms_si, ms_e = ms_si_e_two_runs(x)
            out.append(ms_e / (np.maximum((ms_si - ms_e) / 2, 0.0) + ms_e))
        draws[name] = np.concatenate(out)
    for d in DIMS:
        draws[f"diff_3.5_minus_4_{d}"] = draws[f"G-EVAL-3.5-{d}"] - draws[f"G-EVAL-4-{d}"]
    return draws


def mc_tolerances(sample):
    sd = float(sample.std(ddof=1))
    q = 0.025
    se_q = sd * math.sqrt(q * (1 - q) / BOOT_DRAWS) / (math.exp(-0.5 * 1.959963984540054 ** 2) / math.sqrt(2 * math.pi))
    return 5 * math.sqrt(2) * sd / math.sqrt(BOOT_DRAWS), 5 * math.sqrt(2) * se_q


def content_checks(table, split, reported, cols, run_bootstrap=True):
    """All checks that depend on the data, the split and the results; the file hashes are checked separately."""
    checks, recomputed = [], {}

    def check(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    ids = sorted({k[1] for k in table})
    systems = sorted({k[0] for k in table})
    dev, ev = list(split["development"]), list(split["evaluation"])
    chosen = sorted(np.random.default_rng(SEED_SPLIT).choice(ids, 30, replace=False).tolist())
    check("split rule reproduces the development slice", sorted(dev) == chosen and split.get("seed") == SEED_SPLIT,
          f"default_rng({SEED_SPLIT}).choice(sorted ids, 30, replace=False) gives {len(chosen)} ids; "
          f"{len(set(chosen) & set(dev))} of {len(dev)} split.json development ids match")
    full = len(table) == len(ids) * len(systems) and all((s, a) in table for s in systems for a in ids)
    check("split partitions the articles", not set(dev) & set(ev) and sorted(dev + ev) == ids and len(dev) == 30
          and len(ev) == 70 and systems == list(split["systems"]) and full,
          f"{len(dev)} development + {len(ev)} evaluation of {len(ids)} articles, {len(set(dev) & set(ev))} shared; "
          f"{len(systems)} systems; {len(table)} of {len(ids) * len(systems)} system-article cells present")

    allcols = with_avg(cols)
    names = sorted(n for n, _, _ in allcols)
    with_d = [n for n in GEVAL if "dstudy" in reported["per_metric"].get(n, {})]
    check("columns match the paper's notebook", names == sorted(reported["per_metric"]) and len(with_d) == len(GEVAL),
          f"{len(cols)} notebook columns plus 2 AVG columns = {len(names)}; results list {len(reported['per_metric'])}; "
          f"D-study reported for {len(with_d)} of {len(GEVAL)} G-Eval columns")

    cohort = [a for a in ev if all((s, a) in table for s in systems)]
    raw = {n: raw_cube(table, systems, cohort, c1, c2) for n, c1, c2 in allcols}
    z = {n: normalize_runs(x) for n, x in raw.items()}
    ns, ni = len(systems), len(cohort)
    mine = {"cohort": {"articles": ni, "runs": 2, "systems": ns}, "per_metric": {}, "raw_score_phi": {},
            "secondary_phi_readings": {}}
    degenerate = []
    for n in names:
        mine["per_metric"][n], deg = analyse_column(z[n], n in reported["per_metric"] and "dstudy" in reported["per_metric"][n])
        if deg:
            degenerate.append(n)
    for n in READ_COLUMNS:
        mine["raw_score_phi"][n] = phi_block(*gstudy(raw[n]))
        mine["secondary_phi_readings"][n] = reading(mine["per_metric"][n]["phi"]["phi_ci"])
    p = mine["per_metric"][PRIMARY]["phi"]
    mine["primary"] = {"metric": PRIMARY, "phi": p["phi"], "phi_ci": p["phi_ci"], "reading": reading(p["phi_ci"])}

    auto = [n for n, _, _ in cols if not n.startswith("G-EVAL")]
    identical = [n for n in auto if np.array_equal(raw[n][:, :, 0], raw[n][:, :, 1])]
    ratios = {n: mine["per_metric"][n]["ms"]["e"] / mine["per_metric"][n]["ms"]["si"] for n in identical}
    negative_pass = bool(identical) and all(r < 1e-20 for r in ratios.values())

    noise = reported["controls"]["injected_noise"]
    shift = reported["controls"]["injected_shift"]
    rng = np.random.default_rng(SEED_CONTROLS)
    rouge = z["ROUGE-1"]
    v_si = gstudy(rouge)[2]["si"]
    noisy = rouge + rng.normal(0.0, math.sqrt(v_si), size=rouge.shape)
    my_noise = phi_block(*gstudy(noisy), level=0.999)
    my_noise_pass = my_noise["phi_ci"][0] <= 0.5 <= my_noise["phi_ci"][1]
    shifted = noisy.copy()
    shifted[:, :, 1] += rng.normal(0.0, math.sqrt(2 * 9 * v_si / N_REF), size=ns)[:, None]
    my_shift = sr_block(*gstudy(shifted), ni, level=0.999)
    my_shift_pass = my_shift["share_ci"][0] <= 0.9 <= my_shift["share_ci"][1] and my_shift["p"] < 0.001
    mine["controls"] = {"identical_raw_runs": identical, "negative_pass": negative_pass,
                        "pass": bool(negative_pass and noise.get("pass") is True and shift.get("pass") is True)}

    problems, counter = [], {"leaves": 0, "max_abs_diff": 0.0}
    compare(reported, mine, "", problems, counter)
    sections = {}
    for prob in problems:
        sections.setdefault(prob.split(".")[0].split(":")[0], []).append(prob)
    for sec in ("cohort", "per_metric", "primary", "secondary_phi_readings", "raw_score_phi", "controls"):
        bad = sections.pop(sec, [])
        check(f"results section {sec} reproduces from the data", not bad,
              "; ".join(bad[:4]) + (f" (and {len(bad) - 4} more)" if len(bad) > 4 else "") if bad
              else f"every value in the section matches within {TOL:g} absolute; integers, labels and flags exactly")
    rest = [x for v in sections.values() for x in v]
    check("every value in the results file is checked", not rest,
          f"{counter['leaves']} values compared exactly or within {TOL:g} (largest difference {counter['max_abs_diff']:.2g}); "
          f"bootstrap, injected controls, versions and the rule text are checked below" + (f"; unmatched: {rest[:4]}" if rest else ""))

    rep_deg = sorted(n for n, v in reported["per_metric"].items() if v["phi"].get("degenerate"))
    check("degenerate columns", sorted(degenerate) == rep_deg,
          f"{len(degenerate)} of {len(names)} columns have identical normalized runs "
          f"({len(identical)} with identical raw runs, plus {sorted(set(degenerate) - set(identical))}); results flag {len(rep_deg)}")
    check("negative control recomputed", negative_pass and identical == reported["controls"]["identical_raw_runs"],
          f"{len(identical)} of {len(auto)} automatic columns have identical raw runs on the cohort; largest MS_e / MS_si "
          f"{max(ratios.values()) if ratios else float('nan'):.2g}, threshold 1e-20")

    f_noise = 2 / noise["estimate"] - 1
    ci_noise = phi_interval_from_f(f_noise, (ns - 1) * (ni - 1), (ns - 1) * (ni - 1), 2, 0.999)
    noise_identity = max(abs(a - b) for a, b in zip(ci_noise, noise["ci999"]))
    noise_ok = (noise_identity <= TOL and noise["phi_true"] == 0.5 and noise["ci999"][0] <= 0.5 <= noise["ci999"][1]
                and noise["pass"] is True and my_noise_pass)
    check("injected-noise control", noise_ok,
          f"reported 99.9% interval follows from the reported estimate {noise['estimate']:.4f} through the "
          f"F({(ns - 1) * (ni - 1)}, {(ns - 1) * (ni - 1)}) pivot (largest difference {noise_identity:.2g}) and contains .5; "
          f"independent re-simulation (own draws, seed {SEED_CONTROLS}): estimate {my_noise['phi']:.4f}, "
          f"interval {my_noise['phi_ci'][0]:.4f} to {my_noise['phi_ci'][1]:.4f}, contains .5: {my_noise_pass}")

    theta = shift["estimate"] / ((1 - shift["estimate"]) * N_REF)
    f_shift = 1 + ni * theta
    ci_shift = [share_from_theta(t) for t in sr_interval_from_f(f_shift, ns - 1, (ns - 1) * (ni - 1), ni, 0.999)]
    shift_identity = max(abs(a - b) for a, b in zip(ci_shift, shift["ci999"]))
    p_shift = f_sf(f_shift, ns - 1, (ns - 1) * (ni - 1))
    p_rel = abs(p_shift - shift["p"]) / shift["p"]
    shift_ok = (shift_identity <= TOL and p_rel <= 1e-6 and shift["share_true_100"] == 0.9
                and shift["ci999"][0] <= 0.9 <= shift["ci999"][1] and shift["p"] < 0.001 and shift["pass"] is True
                and my_shift_pass)
    check("injected-shift control", shift_ok,
          f"reported 99.9% interval and p follow from the reported estimate {shift['estimate']:.4f} through the "
          f"F({ns - 1}, {(ns - 1) * (ni - 1)}) pivot (interval difference {shift_identity:.2g}, p relative difference "
          f"{p_rel:.2g}); contains .9 with p {shift['p']:.2g}; independent re-simulation: estimate {my_shift['share']:.4f}, "
          f"interval {my_shift['share_ci'][0]:.4f} to {my_shift['share_ci'][1]:.4f}, p {my_shift['p']:.2g}, passes: {my_shift_pass}")

    gaps, exact_gaps, floor_hits, neg_theta = [], [], 0, []
    for n in GEVAL + ["BLANC"]:
        pm = mine["per_metric"][n]
        v = pm["var"]
        means = z[n].mean(axis=1)
        v_one_run = float((means[:, 0].var(ddof=1) + means[:, 1].var(ddof=1)) / 2)
        cov = float(np.cov(means[:, 0], means[:, 1])[0, 1])
        exact_gaps.append(max(abs(v["s"] + v["sr"] + (v["si"] + v["e"]) / ni - v_one_run), abs(v["s"] + v["si"] / ni - cov)))
        rhs = (v["si"] / ni - v["sr"]) / v_one_run
        gaps.append(abs(pm["stability"] - (pm["alpha_run1"] + pm["alpha_run2"]) / 2 - rhs))
    for n, pm in mine["per_metric"].items():
        if "dstudy" in pm:
            free = articles_needed(pm["var"], floor=1)
            floor_hits += sum(free[k] != pm["dstudy"][k] for k in free)
        if pm["sr"].get("theta") is not None and pm["sr"]["theta"] < 0:
            neg_theta.append(n)
    check("identity: stability minus alpha", max(exact_gaps) <= TOL,
          f"for the {len(exact_gaps)} G-Eval and BLANC columns, with untruncated components, var_s + var_sr + (var_si + var_e) / {ni} "
          f"equals the mean over runs of the variance of one run's {ns} system means and var_s + var_si / {ni} equals their "
          f"covariance between runs (largest difference {max(exact_gaps):.2g}), so implied stability minus alpha at {ni} articles "
          f"equals (var_si / {ni} minus var_sr) / that variance; with the observed Pearson stability and the mean of the two "
          f"run alphas it holds to {max(gaps):.3f}, the gap coming from the geometric against arithmetic mean of the two run variances")
    recomputed["conventions"] = {"dstudy_values_raised_to_2_articles": floor_hits, "columns_with_negative_theta": neg_theta}

    x = z[PRIMARY]
    a_si, a_e = ms_si_e_two_runs(x)
    shortcut = max(abs(a_si - mine["per_metric"][PRIMARY]["ms"]["si"]), abs(a_e - mine["per_metric"][PRIMARY]["ms"]["e"]))
    check("two-run shortcut used by the bootstrap equals the full ANOVA", shortcut <= 1e-12, f"largest difference {shortcut:.2g}")

    if run_bootstrap:
        draws = bootstrap_phi({n: z[n] for n in READ_COLUMNS}, ni, np.random.default_rng(SEED_BOOT))
        worst, disagree, lines = [], [], []
        for n, rep in reported["bootstrap"].items():
            d = draws.get(n)
            if d is None:
                worst.append(f"{n}: not recomputed")
                continue
            mean, ci = float(d.mean()), np.percentile(d, [2.5, 97.5]).tolist()
            tol_mean, tol_ci = mc_tolerances(d)
            dm, dc = abs(mean - rep["mean"]), max(abs(a - b) for a, b in zip(ci, rep["ci95"]))
            if dm > tol_mean or dc > tol_ci or not rep["ci95"][0] <= rep["mean"] <= rep["ci95"][1]:
                worst.append(f"{n}: mean diff {dm:.4f} (tol {tol_mean:.4f}), interval diff {dc:.4f} (tol {tol_ci:.4f})")
            if not n.startswith("diff") and reading(ci) != reading(rep["ci95"]):
                disagree.append(n)
            lines.append(dc)
        missing = sorted(set(draws) - set(reported["bootstrap"]))
        check("article bootstrap agrees within Monte Carlo tolerance", not worst and not disagree and not missing,
              f"{len(reported['bootstrap'])} entries; own resampling of articles ({BOOT_DRAWS} draws, seed {SEED_BOOT}, "
              f"articles shared across columns in each draw, no renormalization); largest interval-end difference "
              f"{max(lines) if lines else float('nan'):.4f}, each within 5 x sqrt(2) Monte Carlo standard errors; readings of the "
              f"9 phi intervals agree: {not disagree}" + (f"; problems: {worst + missing}" if worst or missing else ""))
        recomputed["bootstrap_primary_ci95"] = np.percentile(draws[PRIMARY], [2.5, 97.5]).tolist()

    recomputed.update({
        "primary_endpoint": mine["primary"]["phi"], "primary_ci95": mine["primary"]["phi_ci"],
        "primary_reading": mine["primary"]["reading"], "systems": ns, "evaluation_articles": ni,
        "development_articles": len(dev), "scores_per_column": ns * ni * 2, "columns": len(names),
        "identical_raw_run_columns": len(identical), "degenerate_columns": len(degenerate),
        "secondary_readings": mine["secondary_phi_readings"],
        "injected_noise_resimulated": {"estimate": my_noise["phi"], "ci999": my_noise["phi_ci"], "pass": my_noise_pass},
        "injected_shift_resimulated": {"estimate": my_shift["share"], "ci999": my_shift["share_ci"], "p": my_shift["p"],
                                       "pass": bool(my_shift_pass)},
    })
    return checks, recomputed, z


def file_checks(receipt_rel):
    checks = []

    def check(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    with open(os.path.join(PKG, "PROTOCOL.md"), encoding="utf-8") as f:
        stated = re.search(r"sha256 ([0-9a-f]{64})", f.read()).group(1)
    data_hash = sha256(DATA)
    split = read_json(SPLIT)
    freeze = read_json(FREEZE)
    with gzip.open(os.path.join(PKG, receipt_rel), "rt", encoding="utf-8") as f:
        receipt = json.load(f)
    inputs = receipt.get("input_sha256", {})
    check("data hash", data_hash == stated == split["data_sha256"] == freeze["files"][DATA] == inputs.get(DATA),
          f"CSV sha256 {data_hash[:12]} equals PROTOCOL.md, split.json, freeze.json and the receipt")
    sealed = {rel: sha256(rel) == h for rel, h in freeze["files"].items()}
    check("seal intact", all(sealed.values()),
          f"{sum(sealed.values())} of {len(sealed)} sealed files match freeze.json"
          + (f"; changed: {[k for k, v in sealed.items() if not v]}" if not all(sealed.values()) else ""))
    used = {rel: sha256(rel) == h for rel, h in inputs.items()}
    check("receipt inputs are the sealed files", used and all(used.values()) and all(freeze["files"].get(k) == v for k, v in inputs.items()),
          f"{sum(used.values())} of {len(used)} receipt input hashes match the current files and freeze.json")
    return checks


def version_check(reported):
    with open(os.path.join(PKG, "environment/uv.lock"), encoding="utf-8") as f:
        lock = f.read()
    pins = {m.group(1): m.group(2) for m in re.finditer(r'name = "(numpy|scipy)"\nversion = "([^"]+)"', lock)}
    here = {"python": ".".join(map(str, sys.version_info[:3])), "numpy": np.__version__,
            "scipy": scipy.__version__}
    ok = reported == here and all(reported[k] == v for k, v in pins.items())
    return {"name": "library versions", "ok": ok,
            "detail": f"results {reported}; uv.lock pins {pins}; validator environment {here}"}


def dev_check():
    with open(os.path.join(PKG, "PROTOCOL.md"), encoding="utf-8") as f:
        m = re.search(r"phi for G-EVAL-3\.5-CON was (\.\d+) \(95% interval (\.\d+) to (\.\d+)\)", f.read())
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=DEFAULT_RESULTS)
    ap.add_argument("--receipt", default=DEFAULT_RECEIPT)
    ap.add_argument("--out")
    ap.add_argument("--no-corruption", action="store_true")
    args = ap.parse_args()

    cols = notebook_columns()
    table, used, n_rows, parse_problems = load_table(cols)
    split = read_json(SPLIT)
    reported = read_json(args.results)

    checks = file_checks(args.receipt)
    checks.append({"name": "data rows and cells", "ok": n_rows == 1700 and len(table) == 1700 and not parse_problems,
                   "detail": f"{n_rows} rows, {len(table)} distinct system-article keys, {len(used)} used columns, "
                             f"{len(parse_problems)} empty or non-numeric cells"})
    content, recomputed, z = content_checks(table, split, reported, cols)
    checks += content
    if "versions" in reported:
        checks.append(version_check(reported["versions"]))

    stated = dev_check()
    dev = [a for a in split["development"]]
    systems = sorted({k[0] for k in table})
    lookup = {n: (c1, c2) for n, c1, c2 in cols}
    zdev = normalize_runs(raw_cube(table, systems, dev, *lookup[PRIMARY]))
    dev_block = phi_block(*gstudy(zdev))
    power = read_json(POWER_PHI)["at_dev_estimate"][PRIMARY]["dev_phi"]
    dev_round = [f"{v:.3f}".lstrip("0") for v in [dev_block["phi"]] + dev_block["phi_ci"]]
    checks.append({"name": "development estimate stated in PROTOCOL.md", "ok": bool(stated) and list(stated.groups()) == dev_round
                   and abs(power - dev_block["phi"]) <= TOL,
                   "detail": f"phi on the {len(dev)} development articles {dev_block['phi']:.6f} "
                             f"({dev_block['phi_ci'][0]:.6f} to {dev_block['phi_ci'][1]:.6f}), PROTOCOL.md states "
                             f"{stated.groups() if stated else None}; power-check-phi.json dev_phi {power:.6f}"})

    reversed_table = dict(reversed(list(table.items())))
    rev_checks, _, _ = content_checks(reversed_table, split, reported, cols, run_bootstrap=False)
    checks.append({"name": "row order does not matter", "ok": all(c["ok"] for c in rev_checks),
                   "detail": f"with the data rows in reverse order, {sum(c['ok'] for c in rev_checks)} of {len(rev_checks)} content checks pass"})

    conv = recomputed["conventions"]
    corruption = [] if args.no_corruption else corruption_tests(table, split, reported, cols)
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in corruption)
    record = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "generated": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "inputs": {rel: sha256(rel) for rel in (args.results, DATA, SPLIT, "PROTOCOL.md", FREEZE, args.receipt,
                                                NOTEBOOK, COLNAMES, POWER_PHI)},
        "sources_of_definitions": ["PROTOCOL.md (Methods, Control, Primary endpoint, Secondary measures)",
                                   "paper notebook MetricEval_CaseStudy.Rmd: normalize2, coeff.alpha, stability, column lists",
                                   "col_names.csv for column names"],
        "imports": ["numpy", "scipy.special", "python standard library"],
        "tolerance": {"exact_recomputation": TOL, "bootstrap": "5 x sqrt(2) Monte Carlo standard errors per entry",
                      "p_value": "1e-6 relative"},
        "not_recomputed_exactly": [
            "bootstrap means and intervals: depend on the producer's draw order; recomputed with own draws and compared within Monte Carlo tolerance",
            "injected-noise and injected-shift estimates: depend on the producer's draws; their intervals and p are recomputed from the reported estimates, and the controls are re-simulated with own draws",
        ],
        "convention_differences": [
            f"sr.theta: the results keep theta = var_sr / var_e untruncated, negative in {len(conv['columns_with_negative_theta'])} "
            f"of 11 non-degenerate columns ({', '.join(conv['columns_with_negative_theta'])}); this validator first truncated it at "
            "zero. PROTOCOL.md keeps negative estimates in the record and truncates where a ratio needs it; the share and its "
            "interval are truncated in both, so no share, interval or reading changes.",
            f"dstudy: the results never report fewer than 2 articles; {conv['dstudy_values_raised_to_2_articles']} of 44 values "
            "reach .90 with 1 article by the D-study formula (stability rows of BLANC, G-EVAL-4-AVG and G-EVAL-4-COH). "
            "With a floor of 2 all 44 values reproduce.",
            "BLEURT is spelled BLUERT in the paper's col_names.csv; R's read.csv turns '-' and '*' in CSV headers into '.', "
            "which the notebook column names rely on.",
        ],
        "passed": passed,
        "checks": checks,
        "corruption_tests": corruption,
        "recomputed": recomputed,
    }
    text = json.dumps(record, indent=1, sort_keys=False) + "\n"
    if args.out:
        with open(os.path.join(PKG, args.out), "x", encoding="utf-8") as f:
            f.write(text)
    for c in checks:
        print(("ok  " if c["ok"] else "BAD ") + c["name"])
    for t in corruption:
        print(("rejected " if t["rejected"] else "MISSED   ") + t["name"])
    print(f"passed {passed}; primary phi {recomputed['primary_endpoint']:.6f} "
          f"[{recomputed['primary_ci95'][0]:.6f}, {recomputed['primary_ci95'][1]:.6f}] {recomputed['primary_reading']}")
    return 0 if passed else 1


def corruption_tests(table, split, reported, cols):
    lookup = {n: (c1, c2) for n, c1, c2 in cols}
    c1, c2 = lookup[PRIMARY]
    systems = sorted({k[0] for k in table})
    ev = list(split["evaluation"])
    tests = []

    def run(name, t, s, r):
        checks, _, _ = content_checks(t, s, r, cols)
        failed = [c["name"] for c in checks if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})

    t = copy.deepcopy(table)
    for sys_id in systems:
        vals = [table[(sys_id, a)][c2] for a in ev]
        for a, v in zip(ev, vals[1:] + vals[:1]):
            t[(sys_id, a)][c2] = v
    run("reorder: G-EVAL-3.5-CON run-2 scores shifted by one article within each system (data)", t, split, reported)

    r = copy.deepcopy(reported)
    r["primary"]["phi_ci"] = r["primary"]["phi_ci"][::-1]
    run("reorder: primary interval endpoints swapped (results)", table, split, r)

    t = copy.deepcopy(table)
    t[(systems[0], ev[0])][c1] += 0.05
    run("score change: one G-EVAL-3.5-CON run-1 score in the cohort raised by .05 (data)", t, split, reported)

    r = copy.deepcopy(reported)
    r["primary"]["phi"] += 0.001
    run("score change: primary phi raised by .001 (results)", table, split, r)

    s = copy.deepcopy(split)
    s["development"][0], s["evaluation"][0] = split["evaluation"][0], split["development"][0]
    run("membership change: one development and one evaluation article swapped (split)", table, s, reported)

    t = {k: v for k, v in table.items() if k[0] != systems[-1]}
    run(f"membership change: the 100 rows of system {systems[-1]} removed (data)", t, split, reported)

    t = copy.deepcopy(table)
    for a in ev:
        t[(systems[0], a)][c2], t[(systems[1], a)][c2] = table[(systems[1], a)][c2], table[(systems[0], a)][c2]
    run(f"label flip: run-2 G-EVAL-3.5-CON scores of systems {systems[0]} and {systems[1]} exchanged (data)", t, split, reported)

    r = copy.deepcopy(reported)
    r["primary"]["reading"] = "inconclusive"
    run("label flip: primary reading changed from supported to inconclusive (results)", table, split, r)
    return tests


if __name__ == "__main__":
    sys.exit(main())
