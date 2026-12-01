"""Paper's stability and consistency analysis (Section 4.1.1, Figures 2, 3, 5) on the 30 development articles."""
import json
import sys

import numpy as np

from common import integrity, path, write_json_once
import reliability as rel

FIG3_SEED = 20261202
FIG3_DRAWS = 200


def main(out_rel):
    split = json.load(open(path("results/split.json")))
    if integrity.sha256_file(path(rel.DATA_REL)) != split["data_sha256"]:
        sys.exit("data file hash differs from results/split.json")
    dev, systems = split["development"], split["systems"]
    cols = sorted({c for _, c1, c2 in rel.METRICS for c in (c1, c2)})
    rows = [r for r in rel.read_rows(path(rel.DATA_REL), cols) if r["id"] in set(dev)]
    raw = {name: rel.cube(rows, systems, dev, c1, c2) for name, c1, c2 in rel.METRICS}
    for judge in ("3.5", "4"):
        dims = [f"G-EVAL-{judge}-{d}" for d in ("COH", "CON", "FLU", "REL")]
        raw[f"G-EVAL-{judge}-AVG"] = np.mean([raw[d] for d in dims], axis=0)
    k = 100 / len(dev)
    out = {"n_articles": len(dev), "n_systems": len(systems), "spearman_brown_k": k, "metrics": {}}
    for name, c in raw.items():
        z = rel.normalize_runs(c)
        a30 = rel.alpha(z[:, :, 1])
        se30 = rel.jackknife_se(rel.alpha, z[:, :, 1])
        se100 = rel.jackknife_se(lambda m: rel.spearman_brown(rel.alpha(m), k), z[:, :, 1])
        sd_means = float(z[:, :, 1].mean(axis=1).std(ddof=1))
        out["metrics"][name] = {
            "stability": rel.stability(z[:, :, 0], z[:, :, 1]),
            "alpha_30": float(a30), "alpha_30_jackknife_se": se30,
            "alpha_100_projected": float(rel.spearman_brown(a30, k)), "alpha_100_jackknife_se": se100,
            "sd_system_means_run2": sd_means,
            "runs_identical": bool(np.array_equal(c[:, :, 0], c[:, :, 1])),
        }
    rng = np.random.default_rng(FIG3_SEED)
    out["figure3_unnormalized_run2"] = {}
    for name in rel.GEVAL:
        out["figure3_unnormalized_run2"][name] = {
            str(n): dict(zip(("mean_alpha", "unique_subsets"), rel.mean_alpha_by_size(raw[name][:, :, 1], n, FIG3_DRAWS, rng)))
            for n in (10, 20, 30)}
    write_json_once(out_rel, out)
    for name in ("METEOR", "ROUGE-1", "ROUGE-4", "G-EVAL-3.5-CON", "G-EVAL-4-AVG"):
        m = out["metrics"][name]
        print(f"{name}: stability {m['stability']:.3f}, alpha30 {m['alpha_30']:.3f}, alpha100 {m['alpha_100_projected']:.3f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/baseline/dev-baseline.json")
