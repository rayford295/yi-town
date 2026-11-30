"""E10: the whole development record, counted. Every commit on the public branch is read for its
time on two clocks, the parts of the repository it touches, and whether it changes a test with
the code. Nothing here reads a commit's meaning; e10b_coding.py does that with two models.

python3 e10_record.py  ->  results/e10_record.json
"""
import collections, json, subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
SZ, TX = ZoneInfo("Asia/Shanghai"), ZoneInfo("America/Chicago")
LEVEL_OF = {"home": "met", "voice": "met", "birthday-map": "map", "tattoo": "tattoo", "moments": "moments", "puzzle": "moments",
            "gomoku": "gomoku", "songs": "songs", "music": "songs", "stars": "stars", "poems": "poems", "ring": "ring"}
LATER = {"clinic", "trip", "ask", "dashboard", "photos"}
CEREMONY = {"birthday", "wedding", "theatre", "letter"}
# The commit of the artefact under test: the record is read up to it, whatever HEAD is.
ARTEFACT = "9193c20"


def area(path):
    parts = path.split("/")
    if path.startswith("src/features/"):
        f = parts[2]
        if f in LEVEL_OF: return "levels"
        if f in LATER: return "later products"
        if f in CEREMONY: return "ceremonies"
        if f in ("world", "guide"): return "town"
        return "town"                                     # start, journey, sync, gate, days
    if path.startswith("src/core/i18n"): return "dictionary"
    if path.startswith("src/core/") or path == "src/main.ts" or path.startswith("src/styles"): return "core"
    if path.startswith(("worker/", "mailflow/")): return "later products"
    if path.startswith("paper/") or path.startswith("docs/paper"): return "paper"
    if path.startswith("docs/") or path.lower().startswith("readme") or path in ("LICENSE", "CITATION.cff"): return "documentation"
    if path.startswith(("public/", "ring/")): return "media"
    return "build"


def main():
    raw = subprocess.run(["git", "log", ARTEFACT, "--reverse", "--numstat", "--format=@%h|%aI|%s"], cwd=ROOT, capture_output=True, text=True).stdout
    commits, cur = [], None
    for line in raw.splitlines():
        if line.startswith("@"):
            h, when, subject = line[1:].split("|", 2)
            cur = {"hash": h, "when": when, "subject": subject, "files": []}
            commits.append(cur)
        elif line.strip():
            a, d, path = line.split("\t")
            cur["files"].append((path, 0 if a == "-" else int(a), 0 if d == "-" else int(d)))
    hours = {"texas": [0] * 24, "shenzhen": [0] * 24}
    by_area = collections.Counter(); churn = collections.Counter(); feature_days = collections.defaultdict(set); feature_commits = collections.Counter()
    with_code = with_test = 0
    per_commit = []
    for c in commits:
        t = datetime.fromisoformat(c["when"])
        hours["texas"][t.astimezone(TX).hour] += 1
        hours["shenzhen"][t.astimezone(SZ).hour] += 1
        areas = collections.Counter()
        for path, a, d in c["files"]:
            ar = area(path); areas[ar] += a + d; churn[ar] += a + d
            if path.startswith("src/features/"):
                f = path.split("/")[2]; feature_days[f].add(t.astimezone(TX).date().isoformat())
        for f in {p.split("/")[2] for p, _, _ in c["files"] if p.startswith("src/features/")}:
            feature_commits[f] += 1
        main_area = areas.most_common(1)[0][0] if areas else "build"
        by_area[main_area] += 1
        code = [p for p, _, _ in c["files"] if p.startswith(("src/", "worker/src")) and p.endswith(".ts") and ".test." not in p]
        test = [p for p, _, _ in c["files"] if ".test." in p]
        if code: with_code += 1; with_test += bool(test)
        per_commit.append({"hash": c["hash"], "day": t.astimezone(TX).date().isoformat(), "tx_hour": t.astimezone(TX).hour, "sz_hour": t.astimezone(SZ).hour,
                           "area": main_area, "subject": c["subject"], "files": len(c["files"]), "lines": sum(a + d for _, a, d in c["files"])})
    night_sz = sum(hours["shenzhen"][0:7]); night_tx = sum(hours["texas"][0:7])
    out = {"head": subprocess.run(["git", "rev-parse", "--short", ARTEFACT], cwd=ROOT, capture_output=True, text=True).stdout.strip(),
           "commits": len(commits), "hours": hours, "between_0_and_7": {"shenzhen": night_sz, "texas": night_tx},
           "by_area": dict(by_area.most_common()), "churn": dict(churn.most_common()),
           "code_commits": with_code, "code_commits_with_test": with_test,
           "features": {f: {"commits": feature_commits[f], "days": len(feature_days[f]), "level": LEVEL_OF.get(f)} for f in sorted(feature_commits, key=feature_commits.get, reverse=True)},
           "per_commit": per_commit}
    (Path(__file__).parent / "results" / "e10_record.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print({k: out[k] for k in ("commits", "between_0_and_7", "by_area", "code_commits", "code_commits_with_test")})
    print(out["hours"]); print({f: (v["commits"], v["days"]) for f, v in list(out["features"].items())[:14]})


if __name__ == "__main__":
    main()
