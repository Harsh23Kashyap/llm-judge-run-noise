"""Draw the development slice (30 articles) and the evaluation cohort (the other 70) once."""
import numpy as np

from common import N_DEV, SEED_SPLIT, integrity, path, write_json_once
import reliability as rel


def main():
    cols = sorted({c for _, c1, c2 in rel.METRICS for c in (c1, c2)})
    rows = rel.read_rows(path(rel.DATA_REL), cols)
    articles = sorted({r["id"] for r in rows})
    systems = sorted({r["model_id"] for r in rows})
    empty = {c: sum(1 for r in rows if r[c].strip() == "") for c in cols}
    rng = np.random.default_rng(SEED_SPLIT)
    dev = sorted(rng.choice(articles, N_DEV, replace=False).tolist())
    evaluation = [a for a in articles if a not in set(dev)]
    write_json_once("results/split.json", {
        "data_sha256": integrity.sha256_file(path(rel.DATA_REL)),
        "seed": SEED_SPLIT, "rule": "numpy default_rng(seed).choice(sorted article ids, 30, replace=False)",
        "n_rows": len(rows), "n_articles": len(articles), "n_systems": len(systems), "systems": systems,
        "development": dev, "evaluation": evaluation,
        "empty_cells_in_used_columns": sum(empty.values()),
    })
    print(f"rows {len(rows)}, articles {len(articles)}, systems {len(systems)}, dev {len(dev)}, "
          f"evaluation {len(evaluation)}, empty cells {sum(empty.values())}")


if __name__ == "__main__":
    main()
