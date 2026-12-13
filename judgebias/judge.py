"""Ask a local model for one token and read the whole probability distribution over the possible answers.

A judge that says "7" might be 51% or 99% sure. Reading the probabilities gives a fractional score
(for example 6.83), which shows shifts that whole numbers hide.
"""
import json
import math
import urllib.request

URL = "http://localhost:11434/api/generate"
CHAT = {  # each model's own chat layout; the reply is started for it so the next token is the answer
    "qwen3": "<|im_start|>user\n{p}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n{s}",
    "llama3": "<|begin_of_text|><|start_header_id|>user<|end_header_id|>\n\n{p}<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\n{s}",
    "gemma": "<bos><start_of_turn>user\n{p}<end_of_turn>\n<start_of_turn>model\n{s}",
}
ANSWERS = {"score9": [str(i) for i in range(1, 10)], "score5": [str(i) for i in range(1, 6)], "yesno": ["yes", "no"]}


def layout(model):
    return next(v for k, v in CHAT.items() if model.startswith(k))


def read(top, kind):
    """(value, share of probability on valid answers, most likely answer) from one token's alternatives."""
    mass = dict.fromkeys(ANSWERS[kind], 0.0)
    for t in top:
        key = t["token"].strip().lower()
        if key in mass:
            mass[key] += math.exp(t["logprob"])
    total = sum(mass.values())
    if total == 0:
        return None, 0.0, None
    best = max(mass, key=mass.get)
    value = mass["yes"] / total if kind == "yesno" else sum(int(k) * v for k, v in mass.items()) / total
    return value, total, best


def ask(model, item, timeout=300):
    start = "" if item["kind"] == "yesno" else "Score: "
    body = dict(model=model, prompt=layout(model).format(p=item["prefix"] + item["suffix"], s=start), raw=True, stream=False,
                logprobs=True, top_logprobs=20, keep_alive="10m", options=dict(temperature=0, seed=42, num_ctx=4096, num_predict=1))
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=timeout))
    value, mass, best = read(r["logprobs"][0]["top_logprobs"], item["kind"])
    return dict(value=value, mass=mass, best=best, tokens=r.get("prompt_eval_count"), ms=round(r["total_duration"] / 1e6))
