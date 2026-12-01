"""Check a judge-bench export against the site's data.json and claims.json.

Usage: python3 website/tools/check_export.py <export.json>
Exit 0 when the export's provenance and every value match the data it was made from; exit 1 otherwise.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
PKG = os.path.dirname(SITE)
CASE_KEYS = ("column", "judge", "dimension", "role", "phi", "lo", "hi", "reading", "alpha_1run", "alpha_2run", "claims", "source")


def load_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("FAIL no data.json in website/dist or website/public")


def main(path):
    exp = json.load(open(path))
    data = load_data()
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    if digest != data["data_sha256"]:
        problems.append("data.json body does not match its own data_sha256")
    if exp.get("schema") != 1 or exp.get("kind") != "judge-bench comparison":
        problems.append("not a judge-bench comparison export (schema 1)")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 does not match data.json")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")

    cases = {c["column"]: c for c in data["cases"]}
    needed = set()
    for role in ("selected", "compared"):
        case = exp.get(role)
        if not isinstance(case, dict) or case.get("column") not in cases:
            problems.append(f"{role}: unknown column")
            continue
        ref = cases[case["column"]]
        for key in CASE_KEYS:
            if case.get(key) != ref.get(key):
                problems.append(f"{role} {case['column']} {key}: {case.get(key)!r} != {ref.get(key)!r}")
        needed |= set(ref["claims"].values())
        for key, cid in (("phi", ref["claims"]["phi"]), ("lo", ref["claims"]["interval"]), ("hi", ref["claims"]["interval"]),
                         ("alpha_1run", ref["claims"]["dstudy"]), ("alpha_2run", ref["claims"]["dstudy"])):
            if ref[key] not in claims.get(cid, {}).get("display_values", []):
                problems.append(f"{role} {key} {ref[key]} is not a display value of {cid}")

    sel, cmp_ = exp.get("selected") or {}, exp.get("compared") or {}
    same_dimension = sel.get("dimension") == cmp_.get("dimension") and sel.get("judge") != cmp_.get("judge")
    diff = exp.get("difference")
    if same_dimension:
        ref = next((d for d in data["differences"] if d["dimension"] == sel.get("dimension")), None)
        if diff != ref:
            problems.append("difference does not match data.json for this dimension")
        elif ref:
            needed.add(ref["claim"])
            for key in ("mean", "lo", "hi"):
                if ref[key] not in claims[ref["claim"]]["display_values"]:
                    problems.append(f"difference {key} not a display value of {ref['claim']}")
    elif diff is not None:
        problems.append("difference given for a pair that has none")

    if exp.get("reading_rule") != data["rule"]["text"]:
        problems.append("reading_rule differs from data.json")
    ids = exp.get("claim_ids") or []
    unknown = [c for c in ids if c not in claims]
    if unknown:
        problems.append(f"unknown claim ids: {unknown}")
    missing = sorted(needed - set(ids))
    if missing:
        problems.append(f"claim ids missing from the export: {missing}")

    for p in problems:
        print("FAIL", p)
    if problems:
        return 1
    print(f"PASS export {exp['selected']['column']} vs {exp['compared']['column']}: values, claims {', '.join(ids)} and data_sha256 {data['data_sha256'][:12]} match")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1]))
