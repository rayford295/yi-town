"""E9: what the unit tests execute. Reads vitest's v8 coverage summary and totals it by part of
the site. Produce the summary first, from the repository root:

  npm install --no-save @vitest/coverage-v8@5.0.5
  npx vitest run --coverage --coverage.reporter=json-summary \
      --coverage.reportsDirectory=paper/experiments/results/coverage \
      --coverage.include='src/**/*.ts' --coverage.include='worker/src/**/*.ts'

python3 e09_coverage.py  ->  results/e09_coverage.json
"""
import collections, json
from pathlib import Path
from e10_record import area, ROOT

HERE = Path(__file__).parent
raw = json.loads((HERE / "results" / "coverage" / "coverage-summary.json").read_text())
tot = collections.defaultdict(lambda: collections.Counter())
files = {}
for path, v in raw.items():
    if path == "total":
        continue
    rel = str(Path(path).relative_to(ROOT))
    if rel.endswith(".test.ts"):
        continue
    feat = rel.split("/")[2] if rel.startswith("src/features/") else None
    for g in {area(rel), "all"}:
        for k in ("lines", "branches", "functions"):
            tot[g][k + "_n"] += v[k]["total"]; tot[g][k + "_hit"] += v[k]["covered"]
        tot[g]["files"] += 1; tot[g]["untouched"] += v["lines"]["covered"] == 0
    files[rel] = {"lines": v["lines"]["total"], "pct": v["lines"]["pct"], "feature": feat}
out = {g: {"files": c["files"], "untouched_files": c["untouched"], "lines": c["lines_n"],
           "line_pct": round(100 * c["lines_hit"] / max(1, c["lines_n"]), 1),
           "branch_pct": round(100 * c["branches_hit"] / max(1, c["branches_n"]), 1)} for g, c in tot.items()}
(HERE / "results" / "e09_coverage.json").write_text(json.dumps({"areas": out, "files": files}, indent=1))
for g, v in sorted(out.items(), key=lambda kv: -kv[1]["lines"]): print(g, v)
