"""python eval/run.py dev|test [model]"""
import json
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from trialcheck import check, core, fetch, judge_alone

split = sys.argv[1]
core.MODEL = sys.argv[2] if len(sys.argv) > 2 else core.MODEL
rows = [json.loads(x) for x in open(Path(__file__).parent / f"{split}.jsonl", encoding="utf-8")]
out = []
for r in rows:
    text = fetch(r["pmid"])["abstract"]
    for name, method in ("model alone", judge_alone), ("trialcheck", check):
        start = time.time()
        ok, why = method(r["claim"], text)
        out.append({**r, "method": name, "said": "supported" if ok else "unsupported", "why": why, "seconds": round(time.time() - start, 1)})
json.dump(out, open(Path(__file__).parent / f"results_{split}_{core.MODEL.replace(':', '-')}.json", "w", encoding="utf-8"), indent=1)
for name in "model alone", "trialcheck":
    mine = [o for o in out if o["method"] == name]
    right = Counter((o["error"] or "supported") for o in mine if o["said"] == o["label"])
    print(name, sum(right.values()), "of", len(mine), dict(right), round(sum(o["seconds"] for o in mine) / len(mine), 1), "s each")
    for o in mine:
        if o["said"] != o["label"]:
            print("   MISS", o["error"] or "ok", "|", o["claim"], "|", o["why"][:200])
