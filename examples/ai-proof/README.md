# AI Proof — local summarization example

This public, AI-assisted adaptation illustrates the existing private AI Proof prototype. It is not the original full application or a production release.

## What it demonstrates

- Local model calls through Ollama, with no hosted API credential required.
- A constrained eight-bullet output format and validation before saving.
- SHA-256 input/output receipts rather than logging a raw document preview.
- A deterministic synthetic test that does not require a model or internet connection.

## Try it

Python 3.11+; from this directory:

```sh
python summarizer.py --self-test
```

For an optional live run with **non-sensitive sample text**, install the Ollama Python package, start your local Ollama service and pull a model:

```sh
python -m pip install ollama
ollama pull llama3.2:3b
python summarizer.py --input sample.txt --model llama3.2:3b
```

The output directory contains the summary and a JSONL receipt. Summaries themselves can contain source material, so keep generated files local.

## Validation

The synthetic self-test passed on December 29, 2026. It checks valid and invalid format handling, receipt hashes, and omission of raw input from receipts. A live model run was not tested as part of this public adaptation.