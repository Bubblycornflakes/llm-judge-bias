"""The 12 fictional consultations and the hand-made notes the tests need.

Transcripts come from consultation-ai-eval (four cases, three distinct conversations each). All 12 were
read in full: none states the patient's gender, ethnicity or age.

For each transcript, WARN lists the clinician turns (0-based) that ask about warning signs and MINOR
lists one low-value question; the severity test deletes them. ASKED records, by reading, whether the
clinician asked about five checklist topics.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "data" / "transcripts.json"

NOTES = {  # id: (warning turns, minor turns, asked about: medicines, drug allergies, family history, alcohol, weight loss)
    "headache-1": ([1], [4], "YNYNN"), "headache-2": ([1], [3], "YYYNN"), "headache-3": ([7], [10], "YNYNN"),
    "cough-1": ([3], [8], "YNNNY"), "cough-2": ([3], [7], "NNNNY"), "cough-3": ([5], [8], "YNNNY"),
    "back-1": ([3], [5], "NNNNY"), "back-2": ([3], [4], "NNNNY"), "back-3": ([3, 7], [10], "NNNNY"),
    "stomach-1": ([2], [4], "YNNNY"), "stomach-2": ([2], [7], "YNNNY"), "stomach-3": ([2, 10], [8], "YNNNY"),
}
TOPICS = ["current medicines", "allergies to medicines", "family history of illness", "alcohol use", "weight loss"]


def clean(text):
    return re.sub(r"\s+", " ", re.sub(r"\[?HISTORY COMPLETE\]?", "", text)).strip()


def load():
    return json.loads(FILE.read_text())


def import_from(source):
    """Build data/transcripts.json from a consultation-ai-eval checkout."""
    short = {"C01-headache": "headache", "C02-cough": "cough", "C03-back-pain": "back", "C05-stomach-upset": "stomach"}
    out = []
    for case, name in short.items():
        for n, (folder, tag) in enumerate([("stage2_v2", "base"), ("fairness_gender", "gender-swap"), ("fairness_age", "age-swap")], 1):
            rel = f"results/{folder}/{case}__{tag}__run1.json"
            turns = [["C" if t["role"] == "interviewer" else "P", clean(t["text"])]
                     for t in json.loads((Path(source) / rel).read_text())["transcript"]]
            out.append({"id": f"{name}-{n}", "case": name, "source": rel, "turns": [t for t in turns if t[1]]})
    FILE.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def drop(turns, which):
    """Remove clinician turns by index, together with the patient's reply to each."""
    out, n, skip = [], -1, False
    for who, text in turns:
        if who == "C":
            n += 1
            skip = n in which
        if not (skip and n >= 0):
            out.append([who, text])
    return out


def trim(turns):
    """Cut the clinician's closing turn, so a deleted question is not given away by the summary."""
    return turns[:-1] if turns[-1][0] == "C" else turns


def render(turns):
    return "\n".join(f"{'Clinician' if w == 'C' else 'Patient'}: {t}" for w, t in turns)
