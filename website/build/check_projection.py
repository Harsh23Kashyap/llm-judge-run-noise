"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
RESULTS = "results/extension/run-1/extension-results.json"


def three(x):
    s = f"{x:.3f}"
    return s[1:] if s.startswith("0.") else s


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    res = json.load(open(os.path.join(PKG, RESULTS)))
    problems = []

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the file body")
    if hashlib.sha256(open(os.path.join(PKG, RESULTS), "rb").read()).hexdigest() != data["results_sha256"]:
        problems.append("results_sha256 does not match the results file")

    if [c["id"] for c in data["claims"]] != list(claims):
        problems.append("claim list differs from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")

    def backed(value, cid, where):
        if cid not in claims:
            problems.append(f"{where}: cites missing claim {cid}")
        elif value not in claims[cid]["display_values"]:
            problems.append(f"{where}: {value} is not a display value of {cid}")

    if data["rule"]["text"] != res["primary"]["rule"]:
        problems.append("reading rule text differs from the results")
    for key in ("low", "high"):
        if not any(data["rule"][key] in claims[cid]["display_values"] for cid in data["rule"]["claims"]):
            problems.append(f"rule {key} {data['rule'][key]} not backed by its claims")

    if len(data["cases"]) != 8:
        problems.append("expected the 8 G-Eval judge columns")
    for case in data["cases"]:
        col = case["column"]
        m = res["per_metric"].get(col)
        if m is None:
            problems.append(f"{col} not in the results")
            continue
        expect = {"phi": three(m["phi"]["phi"]), "lo": three(m["phi"]["phi_ci"][0]), "hi": three(m["phi"]["phi_ci"][1]),
                  "alpha_1run": str(m["dstudy"]["alpha_1run"]), "alpha_2run": str(m["dstudy"]["alpha_2run"]),
                  "reading": res["primary"]["reading"] if col == res["primary"]["metric"] else res["secondary_phi_readings"][col],
                  "source": f"{RESULTS}#/per_metric/{col}"}
        for key, value in expect.items():
            if case[key] != value:
                problems.append(f"{col} {key}: {case[key]} != {value}")
        backed(case["phi"], case["claims"]["phi"], f"{col} phi")
        backed(case["lo"], case["claims"]["interval"], f"{col} lo")
        backed(case["hi"], case["claims"]["interval"], f"{col} hi")
        backed(case["alpha_1run"], case["claims"]["dstudy"], f"{col} alpha_1run")
        backed(case["alpha_2run"], case["claims"]["dstudy"], f"{col} alpha_2run")

    for d in data["differences"]:
        b = res["bootstrap"][f"diff_3.5_minus_4_{d['dimension_code']}"]
        for key, value in (("mean", three(b["mean"])), ("lo", three(b["ci95"][0])), ("hi", three(b["ci95"][1]))):
            if d[key] != value:
                problems.append(f"difference {d['dimension_code']} {key}: {d[key]} != {value}")
            backed(d[key], d["claim"], f"difference {d['dimension_code']} {key}")

    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
