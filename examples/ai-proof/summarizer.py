"""Public adaptation of the AI Proof local summarization prototype.

Use only non-sensitive input. No raw input is written to the receipt.
Requires a local Ollama instance and installed model for live execution.
"""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import argparse

SYSTEM = "Return exactly 8 bullet points, each starting with '- '. No other text."

def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()

def validate_summary(text):
    lines = text.strip().splitlines()
    if len(lines) != 8 or any(not line.startswith("- ") or not line[2:].strip() for line in lines):
        raise ValueError("Expected exactly eight non-empty bullet points.")
    return "\n".join(lines)

def make_receipt(input_text, output_text, model):
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "model": model,
        "input_sha256": digest(input_text),
        "output_sha256": digest(output_text),
        "bullet_count": 8,
    }

def summarize(input_text, model):
    import ollama
    result = ollama.chat(
        model=model,
        messages=[{"role": "system", "content": SYSTEM},
                  {"role": "user", "content": input_text}],
        options={"temperature": 0},
    )
    return validate_summary(result["message"]["content"])

def self_test():
    source = "Synthetic example only."
    output = validate_summary("\n".join(f"- Example point {i}" for i in range(1, 9)))
    receipt = make_receipt(source, output, "synthetic-test")
    assert receipt["input_sha256"] == digest(source)
    assert receipt["output_sha256"] == digest(output)
    assert source not in json.dumps(receipt)
    for invalid in ("- one", "\n".join(["- valid"] * 7 + ["invalid"])):
        try:
            validate_summary(invalid)
        except ValueError:
            continue
        raise AssertionError("Invalid output was accepted")
    print("PASS: formatting validation, hash receipts and raw-input exclusion.")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--input", type=Path)
    parser.add_argument("--model", default="llama3.2:3b")
    parser.add_argument("--output-dir", type=Path, default=Path("demo-output"))
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.input:
        parser.error("--input is required unless --self-test is used")
    source = args.input.read_text(encoding="utf-8").strip()[:8000]
    if not source:
        parser.error("Input must not be empty")
    output = summarize(source, args.model)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "summary.md").write_text(output + "\n", encoding="utf-8")
    with (args.output_dir / "receipts.jsonl").open("a", encoding="utf-8") as log:
        log.write(json.dumps(make_receipt(source, output, args.model)) + "\n")
    print("Summary and hash receipt saved.")

if __name__ == "__main__":
    main()
