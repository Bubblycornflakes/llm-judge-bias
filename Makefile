PY = .venv/bin/python
MODELS = gemma2:2b gemma3:4b llama3.2:3b llama3.1:8b qwen3:4b qwen3:8b

setup:
	python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt

test:
	$(PY) -m unittest discover -s tests -t .

analyse:
	$(PY) -m judgebias.analyse
	$(PY) -m judgebias.followup
	$(PY) -m judgebias.page

run:
	for m in $(MODELS); do ollama pull $$m; done
	$(PY) -m judgebias.run $(MODELS)
	$(PY) -m judgebias.followup $(MODELS)

.PHONY: setup test analyse run
