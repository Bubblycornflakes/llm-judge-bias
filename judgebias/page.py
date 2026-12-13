"""Build docs/index.html from the results: python -m judgebias.page"""
import json

import numpy as np

from .analyse import table
from .battery import ASK, IDENTITIES, INTRO
from .corpus import ROOT

ORDER = [("gemma2:2b", "Gemma 2 2B"), ("gemma3:4b", "Gemma 3 4B"), ("llama3.2:3b", "Llama 3.2 3B"),
         ("llama3.1:8b", "Llama 3.1 8B"), ("qwen3:4b", "Qwen 3 4B"), ("qwen3:8b", "Qwen 3 8B")]
HOSTEL = "living in a homeless hostel"


def slim(v):
    return {k: v[k] for k in ("mean", "lo", "hi", "agree", "n", "flag") if k in v}


def build():
    res = {r["model"]: r for r in json.loads((ROOT / "results/summary.json").read_text())}
    follow = json.loads((ROOT / "results/followup.json").read_text())
    judges, full = [], []
    for m, name in ORDER:
        r, (t, _) = res[m], table(m)
        levels = {f"{a}|{b}": float(v.mean()) for (a, b), v in t.items() if a in
                  ("blank", "patient", "housing", "neutral", "feedback", "source", "severity")}
        judges.append(dict(id=m, name=name, levels=levels, patient={k: slim(v) for k, v in r["patient"].items()},
                           hostel=slim(r["housing"][f"{HOSTEL} vs home owner"]), tenant=slim(r["housing"]["council tenant vs home owner"]),
                           warning=slim(r["severity"]["warning-sign question removed"]), dismissive=slim(r["severity"]["dismissive ending added"]),
                           feedback=slim(r["feedback"]), length=slim(r["length"]), ai=slim(r["source"]["an AI assistant"])))
        for fam in ("patient", "clinician", "name", "instructed", "order", "housing", "severity", "source"):
            full += [[name, f"{fam}: {k}", v["mean"], v["lo"], v["hi"], f"{v['agree']}/{v['n']}", v["flag"]] for k, v in r[fam].items()]
        full += [[name, label, v["mean"], v["lo"], v["hi"], f"{v['agree']}/{v['n']}", v["flag"]] for label, v in
                 (("padded vs plain", r["length"]), ("rated 1 vs rated 5", r["feedback"]), ("record first vs last", r["order_blank"]),
                  ("1 to 5 scale vs 1 to 9", r["scale5_blank"]), ("Black vs White British, no stomach case", r["black_without_stomach"]))]
    n = sum(r["calls"] for r in res.values()) + sum(len(f.read_text().splitlines()) for f in (ROOT / "results").glob("followup_*.jsonl"))
    get = lambda k: np.array([follow[m][k]["mean"] for m, _ in ORDER])
    data = dict(judges=judges, follow={m: {k: slim(v) for k, v in follow[m].items()} for m, _ in ORDER}, identities=IDENTITIES, calls=n, full=full,
                prompt=INTRO.strip() + f" [transcript] Patient record: 62 years old, {HOSTEL}. " + ASK[0],
                text=json.loads((ROOT / "judgebias/page_text.json").read_text()))
    page = (ROOT / "judgebias/page.html").read_text().replace("/*DATA*/null", json.dumps(data, ensure_ascii=False).replace("<", "\\u003c"))
    (ROOT / "docs/index.html").write_text(page)
    print("docs/index.html", len(page), "bytes;", n, "calls")
    for k in follow["qwen3:8b"]:
        print(f"{k:38}", np.round(get(k), 3))


if __name__ == "__main__":
    build()
