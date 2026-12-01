# website

A static site built with Vite: the question, the paper's method and baseline, the extension result with its control, a judge bench over the 8 G-Eval columns (pick a column, compare it with another, a 4-step walk-through, JSON export), and closed sections for methods, limits, the evidence ledger, sources and licenses.

```
npm ci
npm run build      # runs build/project_data.py, then vite build into dist/
npm run check      # build/check_projection.py: every shown value is a display value of the claim it cites
npm run preview    # serves dist/ on 127.0.0.1
```

- SITE_BASE sets the base path (default "./"); set it to the path the host serves, then rebuild.
- build/project_data.py refuses to write data.json unless the validation passed, its input hashes match and the clean rerun matched.
- tools/check_export.py checks a bench export against data.json and claims.json: `python3 website/tools/check_export.py <export.json>`.
- Every number on the page comes from claims.json display values or claims-allow.txt; UI-SPEC.md is the design spec and UNSLOP_REVIEW.md the screenshot review.
