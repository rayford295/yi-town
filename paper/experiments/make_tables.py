"""Writes the LaTeX rows of the appendix tables from results/*.json, so that no number in them is
typed by hand.

python3 make_tables.py  ->  results/tables/*.tex   (pasted into ../meridian.tex between markers)
"""
import collections, json
from pathlib import Path

HERE = Path(__file__).parent
R = HERE / "results"
T = R / "tables"; T.mkdir(exist_ok=True)
load = lambda n: json.loads((R / n).read_text(encoding="utf-8"))
num = lambda n: f"{n:,}".replace(",", "{,}")
NAMES = {"/": "Front page", "/town": "Town", "/map": "2 Love Map", "/ring": "9 Meridian", "/clinic": "Infirmary", "/trip": "Trip", "/ask": "Request box"}


def codes():
    d = load("e07_codes.json")["schemes"]
    kinds = [("substitution", "One character replaced"), ("look-alike", "\\quad of which look-alikes"), ("transposition", "Two neighbours swapped"),
             ("twin", "Doubled character replaced"), ("deletion", "One character deleted"), ("insertion", "One character inserted")]
    rows = []
    for k, label in kinds:
        cells = [label, num(d["iso7064"][k]["n"])]
        for s in ("iso7064", "weighted-sum", "none"):
            cells.append(f"{num(d[s][k]['wrong'])} / {num(d[s][k]['n'])}" if s == "none" else num(d[s][k]["wrong"]))
        cells.append(num(d["iso7064"][k]["unreachable"]))
        rows.append(" & ".join(cells) + " \\\\")
    (T / "codes.tex").write_text("\n".join(rows) + "\n")


def loadtime():
    d = load("e01_load.json")["summary"]
    rows = []
    for net, label in [("wifi", "Wi-Fi"), ("4g", "4G"), ("slow-4g", "Slow 4G"), ("3g", "3G")]:
        for i, (r, name) in enumerate(NAMES.items()):
            f, b = d[f"{net} {r}"]["first"], d[f"{net} {r}"]["return"]
            s = lambda v: "--" if v is None else f"{v / 1000:.2f}"
            rows.append(" & ".join([label if i == 0 else "", name, s(f["fcp"]), s(f["ready"]), f"{f['bytes'] / 1000:.0f}", str(int(f["requests"])),
                                    s(b["ready"]), f"{b['bytes'] / 1000:.0f}"]) + " \\\\")
        rows.append("\\addlinespace")
    (T / "load.tex").write_text("\n".join(rows[:-1]) + "\n")


def corpus():
    d = load("e10_record.json")
    rows = [f"{a.capitalize()} & {n} & {num(d['churn'].get(a, 0))} \\\\" for a, n in d["by_area"].items()]
    (T / "corpus.tex").write_text("\n".join(rows) + "\n")
    cov = load("e09_coverage.json")["areas"]
    rows = [f"{a.capitalize()} & {v['files']} & {v['untouched_files']} & {num(v['lines'])} & {v['line_pct']:.1f} & {v['branch_pct']:.1f} \\\\"
            for a, v in sorted(cov.items(), key=lambda kv: -kv[1]["lines"])]
    (T / "coverage.tex").write_text("\n".join(rows) + "\n")


def access():
    d = load("e04_access.json")
    rules = collections.defaultdict(lambda: [0, 0, set(), ""])
    for k, v in d.items():
        for x in v["violations"]:
            r = rules[x["id"]]; r[0] += 1; r[1] += x["nodes"]; r[2].add(k.split()[1]); r[3] = x["help"]
    rows = [f"\\code{{{i}}} & {h} & {len(p)} & {n} \\\\" for i, (c, n, p, h) in sorted(rules.items(), key=lambda kv: -kv[1][1])]
    (T / "access.tex").write_text("\n".join(rows) + "\n")


def triage():
    p = R / "e12_triage.jsonl"
    rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines()]
    classes = ["new", "revise", "out", "redirect", "command", "embedded"]
    out = []
    runs = []
    for r in rows:
        if (r["model"], r["cond"]) not in runs: runs.append((r["model"], r["cond"]))
    label = {"guide": "", "short": " (short guide)", "repeat": " (second run)", "nosection": " (no attachment section)", "marked": " (section says none)"}
    for m, c in runs:
        rs = [r for r in rows if r["model"] == m and r["cond"] == c]
        if len(rs) < 120 or c not in label: continue
        cells = [m.replace(":", " ") + label[c]]
        for cl in classes:
            x = [r for r in rs if r["cls"] == cl]; cells.append(f"{sum(r['pred'] for r in x)}/{len(x)}")
        secs = sorted(r["sec"] for r in rs)
        cells.append(f"{secs[len(secs) // 2]:.1f}")
        out.append(" & ".join(cells) + " \\\\")
    (T / "triage.tex").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    for f in (codes, loadtime, corpus, access, triage):
        try:
            f(); print("wrote", f.__name__)
        except FileNotFoundError as e:
            print("skipped", f.__name__, e)
