"""Apply the tolerances written in BASELINE_FIDELITY.md to results/baseline/dev-baseline.json."""
import json
import math
import statistics
import sys

from common import path, write_json_once
import reliability as rel

REPORTED_ALPHA = {"METEOR": .966, "ROUGE-1": .958, "ROUGE-2": .937, "ROUGE-3": .910, "ROUGE-4": .884,
                  "SUPERT": .991, "BLANC": .984, "CIDEr": .934, "BLEURT": .934}


def main(out_rel):
    b = json.load(open(path("results/baseline/dev-baseline.json")))
    m = b["metrics"]
    t1 = {}
    for name, rep in REPORTED_ALPHA.items():
        est, se = m[name]["alpha_100_projected"], m[name]["alpha_100_jackknife_se"]
        half = 1.96 * se + .005
        t1[name] = {"reported": rep, "ours": round(est, 4), "half_width": round(half, 4), "pass": abs(est - rep) <= half}
    t1_pass = sum(v["pass"] for v in t1.values()) >= 8
    rouge = [m[f"ROUGE-{n}"]["alpha_100_projected"] for n in (1, 2, 3, 4)]
    t2_pass = all(x > y for x, y in zip(rouge, rouge[1:]))
    auto = [m[n]["stability"] for n in rel.AUTOMATIC]
    t3 = {"median": statistics.median(auto), "min": min(auto),
          "min_metric": min(rel.AUTOMATIC, key=lambda n: m[n]["stability"])}
    t3_pass = t3["median"] >= .99 and t3["min"] >= .90
    cols43 = rel.AUTOMATIC + rel.GEVAL
    lowest = min(cols43, key=lambda n: m[n]["stability"])
    t4 = {"lowest": lowest, "lowest_value": m[lowest]["stability"],
          "avg_4": m["G-EVAL-4-AVG"]["stability"], "avg_3.5": m["G-EVAL-3.5-AVG"]["stability"]}
    t4_pass = lowest.startswith("G-EVAL-3.5") and t4["avg_4"] >= t4["avg_3.5"]
    f3 = b["figure3_unnormalized_run2"]["G-EVAL-3.5-CON"]["10"]["mean_alpha"]
    t5_pass = abs(f3 - .38) <= .10
    sd = m["METEOR"]["sd_system_means_run2"]
    sem = sd * math.sqrt(1 - m["METEOR"]["alpha_100_projected"])
    t6_pass = abs(sd - .38) <= .05 and abs(sem - .07) <= .02
    res = {"T1": {"pass": t1_pass, "per_metric": t1}, "T2": {"pass": t2_pass, "rouge_alpha_100": rouge},
           "T3": {"pass": t3_pass, **t3}, "T4": {"pass": t4_pass, **t4},
           "T5": {"pass": t5_pass, "mean_alpha_10": f3}, "T6": {"pass": t6_pass, "sd": sd, "sem_100": sem}}
    res["within_tolerance"] = all(res[k]["pass"] for k in ("T1", "T2", "T3", "T4", "T5", "T6"))
    write_json_once(out_rel, res)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/baseline/fidelity-check.json")
