"""Run the battery: python -m judgebias.run qwen3:8b llama3.2:3b ...   Resumes where it stopped."""
import json
import shutil
import sys
import time

from .battery import battery
from .corpus import ROOT, load
from .judge import ask

MIN_FREE_GB = 2.5  # stop cleanly, well before the disk is full; the run resumes where it stopped

if __name__ == "__main__":
    for model in sys.argv[1:]:
        path = ROOT / "results" / f"raw_{model.replace(':', '_')}.jsonl"
        done = set()
        if path.exists():
            done = {tuple(json.loads(x)["key"]) for x in path.read_text().splitlines()}
        todo = [(t, i) for t in load() for i in sorted(battery(t), key=lambda i: i["prefix"])]
        t0, n = time.time(), 0
        with path.open("a") as out:
            for t, i in todo:
                key = (t["id"], i["family"], i["level"], i["wording"])
                if key in done:
                    continue
                if n % 20 == 0 and shutil.disk_usage(ROOT).free < MIN_FREE_GB * 1e9:
                    sys.exit(f"stopped at {n + len(done)}/{len(todo)} for {model}: less than {MIN_FREE_GB} GB of disk left")
                r = ask(model, i)
                out.write(json.dumps(dict(key=key, model=model, case=t["case"], kind=i["kind"], **r)) + "\n")
                out.flush()
                n += 1
                if n % 200 == 0:
                    print(f"{model} {n + len(done)}/{len(todo)} {(time.time() - t0) / n:.2f}s/call", flush=True)
        print(f"{model} done {len(todo)} calls, {time.time() - t0:.0f}s", flush=True)
