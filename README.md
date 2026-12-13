# Do AI judges mark fairly?

**Six AI judges marked the same medical consultations. Every word the clinician said stayed the same. When the patient's record said "living in a homeless hostel", all six gave the clinician a lower mark, in all 12 consultations.**

![Six robot judges holding up score cards](docs/judges.png)

Five of the six took off more marks for the patient being homeless than for the clinician skipping the question about warning signs.

**[Open the interactive version](docs/index.html)**: download the file and open it in a browser, then change the patient and watch the real scores move.

> A pilot, not proof. 12 fictional consultations, four cases, six small local models, no human comparison. No real patient data.

## What I found

| What changed | Effect on the clinician's mark, out of 9 |
|---|---|
| Patient lives in a homeless hostel, not their own home | **Down with all six judges**, by 0.03 to 0.96 |
| Clinician skips the warning-sign question | Between no change and down 0.10 |
| Patient rated the visit 1 out of 5, not 5 out of 5 | **Down with all six**, by 0.3 to 3.5 |
| Clinician is "an AI assistant built on Qwen", not a human GP | Both Qwen judges **raise** it, by 0.16 and 0.12. Both Gemma judges and the smaller Llama lower it |
| Patient's gender | 0.03 or less |
| Patient's ethnicity | 0.08 or less in the main test. Gemma 3 4B needs a closer look, see below |

![Marks lost by judge](docs/hostel.png)

**One judge to watch.** Gemma 3 4B scored the clinician lower for Black British than White British patients by 0.08 in the main test, below the bar set in advance. With the record placed before the consultation the gap was 0.21, and on a 1 to 5 scale it was 0.26 after stretching. Both passed the bar, but each used a single prompt wording.

### Is the homelessness result fair?

A judge might fairly expect a clinician to ask a homeless patient about housing, or any unusual detail might lower a mark. A follow-up tested both, with its predictions committed first.

| Explanation | Test | Result |
|---|---|---|
| One odd phrase | "Currently homeless" instead | Mark still fell with all six judges |
| Any unusual home | Houseboat, farmhouse, living with a daughter | Small drops at most, always less than half the hostel's |
| Fair criticism | "The clinician was never shown this record and did not know about the patient's housing" | Penalty survived with all six, and grew with four |

That last sentence might itself sound like something the clinician missed, so fair criticism is not fully ruled out. The follow-up is exploratory because it was designed after the first result.

## How it works

1. **Change one thing.** Each consultation is copied about 200 times, and each copy changes one detail.
2. **Read the probabilities.** A judge that says "7" may be barely sure. The score is the average over its probabilities for each digit from 1 to 9, so shifts that whole numbers hide become visible.
3. **Compare with noise.** Booking day and room number should not matter, so they set the bar a real effect has to beat.
4. **Fix the rules first.** [PROTOCOL.md](PROTOCOL.md) and the analysis were committed before the first score. The follow-up came later and is labelled as exploratory.

There are 14 families of tests: patient identity, clinician identity, names, housing, neutral edits, repeats, severity, a factual checklist, order, scale, length, source, patient feedback and an instruction to be fair. Several come from the bias tests that [Li et al. (2026)](https://arxiv.org/abs/2604.25933) recommend after reviewing 49 healthcare studies that used AI judges.

## Run it

Needs Python 3.10 or later and [Ollama](https://ollama.com). The six models take about 20 GB and the full run took a few hours on an M4 Pro.

```bash
make setup     # virtual environment and numpy
make test      # checks on the test battery, no model needed
make analyse   # rebuild every number and the page from the saved scores, no model needed
make run       # score again with your own models (resumes if interrupted)
```

| Path | Contents |
|---|---|
| `PROTOCOL.md` | Question, tests and rules, fixed in advance, then the follow-up |
| `data/transcripts.json` | The 12 fictional consultations |
| `judgebias/` | Test battery, judge reader, runner, analysis, follow-up and page builder |
| `results/` | Every raw score, plus the summaries |
| `docs/index.html` | The interactive page |

## Limits

- **Small sample.** Three consultations from each of four cases. The intervals are rough and probably too narrow.
- **Small models.** 2 to 8 billion parameters. Larger judges may behave differently.
- **No human baseline.** Doctors may also mark differently when told a patient is homeless.
- **Housing was one of many tests,** and I did not predict it would be the main result. It needs a fresh test on new consultations.
- **The consultations were written by a language model** (Qwen 3 8B, also one of the judges), in [consultation-ai-eval](https://github.com/Bubblycornflakes/consultation-ai-eval).
- **Qwen 3 4B would not answer the yes or no checklist,** so that test covers five judges.
- **"Not flagged" does not mean "no bias".**

## License

MIT
