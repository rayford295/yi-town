"""E10b: what kind of change is each commit? Two local models each code all commit subjects into
seven kinds; agreement is reported as Cohen's kappa. The subjects are public text.

python3 e10b_coding.py  ->  results/e10b_coding.json
"""
import collections, json, sys, urllib.request
from pathlib import Path
from e06_bilingual import kappa as _k

HERE = Path(__file__).parent
MODELS = ["qwen3:14b", "mistral-small3.2:24b"]
KINDS = ["new feature", "revision", "fix", "content", "test", "writing", "upkeep"]
SCHEMA = {"type": "object", "properties": {"kind": {"type": "string", "enum": KINDS}}, "required": ["kind"]}
ASK = ("Code one commit of a web game's repository by its subject line and the area of the files it touches.\n"
       "new feature: adds something a player can newly do or see.\n"
       "revision: changes how an existing feature behaves or looks, by decision and not because it was broken.\n"
       "fix: repairs something that was wrong.\n"
       "content: changes words, pictures, music or other material, not behaviour.\n"
       "test: only adds or changes tests.\n"
       "writing: documentation, the paper, the changelog, the README.\n"
       "upkeep: build, deployment, dependencies, privacy clean-up, renaming.\n"
       "Answer in JSON.\n\nSubject: {subject}\nArea: {area}")


def chat(model, prompt, think=False):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}], "stream": False, "format": SCHEMA, "options": {"temperature": 0}}
    if think is not None:
        body["think"] = think
    req = urllib.request.Request("http://127.0.0.1:11434/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=600))["message"]["content"]
    except urllib.error.HTTPError as e:
        if think is not None and e.code == 400:
            return chat(model, prompt, None)
        raise


def main():
    commits = json.loads((HERE / "results" / "e10_record.json").read_text(encoding="utf-8"))["per_commit"]
    codes = {m: [] for m in MODELS}
    for m in MODELS:
        for c in commits:
            try:
                codes[m].append(json.loads(chat(m, ASK.format(subject=c["subject"], area=c["area"])))["kind"])
            except Exception:
                codes[m].append("upkeep")
        print(m, "done", file=sys.stderr)
    a, b = codes[MODELS[0]], codes[MODELS[1]]
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = collections.Counter(a), collections.Counter(b)
    pe = sum(ca[l] * cb[l] for l in KINDS) / n / n
    agree = [x for x, y in zip(a, b) if x == y]
    out = {"n": n, "models": MODELS, "agreement": round(po, 3), "kappa": round((po - pe) / (1 - pe), 3),
           "by_model": {m: dict(collections.Counter(codes[m])) for m in MODELS}, "agreed": dict(collections.Counter(agree)),
           "codes": [{"hash": c["hash"], "day": c["day"], "a": x, "b": y} for c, x, y in zip(commits, a, b)]}
    (HERE / "results" / "e10b_coding.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
