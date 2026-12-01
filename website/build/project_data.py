"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RESULTS = "results/extension/run-1/extension-results.json"

DIMENSIONS = [("COH", "coherence"), ("CON", "consistency"), ("FLU", "fluency"), ("REL", "relevance")]
JUDGES = [("3.5", "GPT-3.5"), ("4", "GPT-4")]

# Which claim carries each shown value. The projection check confirms every value appears in that claim's display_values.
CLAIM_FOR = {
    "G-EVAL-3.5-CON": {"phi": "C1", "interval": "C1", "reading": "C2", "dstudy": "C6"},
    "G-EVAL-4-CON": {"phi": "C8", "interval": "C8", "reading": "C11", "dstudy": "C23"},
}
DIFF_CLAIM = {"CON": "C8", "COH": "C9", "FLU": "C9", "REL": "C9"}


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def three(x):
    """Format a share the way claims.json writes it: three decimals, no leading zero."""
    s = f"{x:.3f}"
    return s[1:] if s.startswith("0.") else s


def role(column):
    if column == "G-EVAL-3.5-CON":
        return "primary"
    if column == "G-EVAL-4-CON":
        return "control judge"
    return "exploratory"


def build_cases(res):
    cases = []
    for code, dim in DIMENSIONS:
        for jcode, judge in JUDGES:
            col = f"G-EVAL-{jcode}-{code}"
            m = res["per_metric"][col]
            claims = CLAIM_FOR.get(col, {"phi": "C11", "interval": "C22", "reading": "C11", "dstudy": "C23"})
            reading = res["primary"]["reading"] if col == res["primary"]["metric"] else res["secondary_phi_readings"][col]
            cases.append({
                "column": col, "judge": judge, "dimension": dim, "dimension_code": code, "role": role(col),
                "phi": three(m["phi"]["phi"]), "lo": three(m["phi"]["phi_ci"][0]), "hi": three(m["phi"]["phi_ci"][1]),
                "reading": reading,
                "alpha_1run": str(m["dstudy"]["alpha_1run"]), "alpha_2run": str(m["dstudy"]["alpha_2run"]),
                "claims": claims,
                "source": f"{RESULTS}#/per_metric/{col}",
            })
    return cases


def build_differences(res):
    out = []
    for code, dim in DIMENSIONS:
        b = res["bootstrap"][f"diff_3.5_minus_4_{code}"]
        out.append({"dimension": dim, "dimension_code": code, "mean": three(b["mean"]), "lo": three(b["ci95"][0]), "hi": three(b["ci95"][1]),
                    "claim": DIFF_CLAIM[code], "source": f"{RESULTS}#/bootstrap/diff_3.5_minus_4_{code}"})
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    rerun = json.load(open(os.path.join(PKG, "results", "rerun.json")))
    assert rerun["matched"] is True, "clean rerun did not match"
    res = json.load(open(os.path.join(PKG, RESULTS)))
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {
        "schema": 1, "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
        "rule": {"low": ".4", "high": ".6", "claims": ["C2", "C11"], "text": res["primary"]["rule"]},
        "cases": build_cases(res),
        "differences": build_differences(res),
        "results_sha256": sha256(os.path.join(PKG, RESULTS)),
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
