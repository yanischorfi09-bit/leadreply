import argparse
import sys
from pathlib import Path
import urllib.error
import urllib.request
import json

OLLAMA_URL = "http://localhost:11434/api/generate"

TONES = {
    "professional": "Use a professional, clear, courteous tone.",
    "friendly": "Use a warm, approachable, friendly tone.",
    "concise": "Be very concise while remaining polite and helpful.",
}

def build_prompt(message: str, tone: str) -> str:
    instruction = TONES[tone]
    return (
        "You help a small business write customer replies. "
        "Write only a suggested reply; do not claim that anything has been done. "
        "Do not invent prices, dates, policies, or promises. "
        f"{instruction}\n\nCustomer message:\n{message}\n\nSuggested reply:"
    )

def generate_reply(message: str, model: str, tone: str) -> str:
    payload = json.dumps({
        "model": model,
        "prompt": build_prompt(message, tone),
        "stream": False,
    }).encode("utf-8")
    request = urllib.request.Request(
        OLLAMA_URL, data=payload, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise RuntimeError(
            "Could not reach Ollama at http://localhost:11434. "
            "Make sure Ollama is installed and running."
        ) from exc
    result = data.get("response", "").strip()
    if not result:
        raise RuntimeError("The model returned an empty response.")
    return result

def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Draft customer replies with a local Ollama model."
    )
    parser.add_argument("--model", default="llama3.2", help="Ollama model name")
    parser.add_argument(
        "--tone", choices=TONES.keys(), default="professional",
        help="Writing tone"
    )
    parser.add_argument("--input", type=Path, help="Read the customer message from a text file")
    args = parser.parse_args(argv)

    if args.input:
        try:
            message = args.input.read_text(encoding="utf-8").strip()
        except OSError as exc:
            print(f"Error reading input file: {exc}", file=sys.stderr)
            return 1
    else:
        print("Paste the customer's message, then finish input with Ctrl+D (or Ctrl+Z, Enter on Windows):")
        message = sys.stdin.read().strip()

    if not message:
        print("Please provide a non-empty customer message.", file=sys.stderr)
        return 2

    try:
        draft = generate_reply(message, args.model, args.tone)
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print("\n--- DRAFT REPLY (review before sending) ---\n")
    print(draft)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
