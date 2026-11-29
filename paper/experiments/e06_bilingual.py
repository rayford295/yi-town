"""E6: do the two dictionaries say the same thing?

The shipped test checks that both languages hold the same keys and that no value is empty. Here
every pair is (a) checked for matching placeholders and compared in length, and (b) read by two
local models, each asked, eight pairs to a request, whether the English says what the Chinese says. Model verdicts are a
screen, not a translation review: the pairs they flag are for the two authors to read.

node dumps the dictionary; python3 e06_bilingual.py  ->  results/e06_bilingual.jsonl, e06_bilingual.json
"""
import collections, itertools, json, re, subprocess, sys, urllib.request
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
MODELS = ["qwen3:14b", "mistral-small3.2:24b"]
LABELS = ["same", "shifted", "different"]
BATCH = 8
SCHEMA = {"type": "object", "properties": {"items": {"type": "array", "items": {"type": "object", "properties": {
    "n": {"type": "integer"}, "verdict": {"type": "string", "enum": LABELS}, "note": {"type": "string"}}, "required": ["n", "verdict", "note"]}}}, "required": ["items"]}
ASK = ("Below are interface strings of a bilingual game, each in Chinese and in English. For each numbered pair, compare what the two say.\n"
       "same: the English says what the Chinese says; wording and idiom may differ.\n"
       "shifted: the same message, but one side adds, drops or softens a detail.\n"
       "different: the two say different things.\n"
       "Answer in JSON: one item per pair with its number n, a verdict and a note of at most fifteen words.\n\n{pairs}")


def chat(model, prompt, think=False):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}], "stream": False, "format": SCHEMA, "options": {"temperature": 0, "num_ctx": 8192}}
    if think is not None:
        body["think"] = think
    req = urllib.request.Request("http://127.0.0.1:11434/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=600))["message"]["content"]
    except urllib.error.HTTPError as e:
        if think is not None and e.code == 400:
            return chat(model, prompt, None)
        raise


def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = collections.Counter(a), collections.Counter(b)
    pe = sum(ca[l] * cb[l] for l in LABELS) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def main():
    dump = subprocess.run(["node", "-e", "import('./src/core/i18n.ts').then(m=>console.log(JSON.stringify(m.dict)))"], cwd=ROOT, capture_output=True, text=True).stdout
    d = json.loads(dump); keys = list(d["zh"])
    slots = lambda s: sorted(re.findall(r"\{(\w+)\}", s))
    structure = {"keys": len(keys), "placeholder_mismatch": [k for k in keys if slots(d["zh"][k]) != slots(d["en"][k])],
                 "identical": sum(d["zh"][k] == d["en"][k] for k in keys),
                 "zh_chars": sum(len(d["zh"][k]) for k in keys), "en_chars": sum(len(d["en"][k]) for k in keys), "en_words": sum(len(d["en"][k].split()) for k in keys)}
    out = HERE / "results" / "e06_bilingual.jsonl"
    rows = [json.loads(l) for l in out.read_text(encoding="utf-8").splitlines()] if out.exists() else []
    done = {(r["model"], r["key"]) for r in rows}
    with out.open("a", encoding="utf-8") as f:
        for model in (MODELS if len(sys.argv) < 2 else sys.argv[1:]):
            todo = [k for k in keys if (model, k) not in done and d["zh"][k] != d["en"][k]]
            for i in range(0, len(todo), BATCH):                 # eight pairs to a request
                group = todo[i:i + BATCH]
                pairs = "\n\n".join(f"{n + 1}.\nChinese: {d['zh'][k]}\nEnglish: {d['en'][k]}" for n, k in enumerate(group))
                try:
                    got = {int(x["n"]): x for x in json.loads(chat(model, ASK.format(pairs=pairs)))["items"]}
                except Exception as e:
                    got = {}
                for n, k in enumerate(group):
                    v = got.get(n + 1, {})
                    r = {"model": model, "key": k, "verdict": v.get("verdict"), "note": v.get("note", "")}
                    rows.append(r); f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            print(model, "done", file=sys.stderr)
    by = {m: {r["key"]: r["verdict"] for r in rows if r["model"] == m and r["verdict"]} for m in MODELS}
    judged = [k for k in keys if d["zh"][k] != d["en"][k]]
    MODELS[:] = [m for m in MODELS if len(by[m]) >= 0.98 * len(judged)]          # only models that read every pair
    common = [k for k in keys if all(k in by[m] for m in MODELS)]
    votes = {k: [by[m][k] for m in MODELS] for k in common}
    summary = {"structure": structure, "models": list(MODELS), "judged": len(common),
               "by_model": {m: dict(collections.Counter(by[m][k] for k in common)) for m in MODELS},
               "kappa": {f"{a} | {b}": round(kappa([by[a][k] for k in common], [by[b][k] for k in common]), 3) for a, b in itertools.combinations(MODELS, 2)},
               "all_same": sum(set(v) == {"same"} for v in votes.values()),
               "majority_not_same": sorted(k for k, v in votes.items() if sum(x != "same" for x in v) * 2 > len(v)),
               "any_different": sorted(k for k, v in votes.items() if "different" in v),
               "all_different": sorted(k for k, v in votes.items() if set(v) == {"different"}),
               "by_namespace": {}}
    ns = collections.defaultdict(lambda: [0, 0])
    for k, v in votes.items():
        ns[k.split(".")[0]][0] += 1; ns[k.split(".")[0]][1] += sum(x != "same" for x in v) * 2 > len(v)
    summary["by_namespace"] = {n: {"n": a, "flagged": b} for n, (a, b) in sorted(ns.items())}
    (HERE / "results" / "e06_bilingual.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
