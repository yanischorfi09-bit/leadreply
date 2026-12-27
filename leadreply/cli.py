import argparse
import sys
from pathlib import Path
import urllib.error
import urllib.request
import json

OLLAMA_URL = "http://localhost:11434/api/generate"

TONES = {
    "professional": "Réponds avec un ton professionnel, poli et clair.",
    "friendly": "Réponds avec un ton chaleureux, naturel et empathique.",
    "concise": "Réponds en 2 ou 3 phrases maximum, de manière directe et polie.",
}


def build_prompt(message: str, tone: str) -> str:
    instruction = TONES[tone]
    return (
        "You are a professional customer support assistant. "
        "Write a natural, helpful reply in the same language as the customer's message. "
        "Follow these strict rules:\n"
        "- Write only the reply to the customer.\n"
        "- Never claim that you will check, investigate, track, contact, refund, replace, or process anything.\n"
"- Never claim to have access to customer accounts, orders, or company systems.\n"
"- Do not suggest refunds, replacements, pickups, or other solutions unless the customer provides an official policy.\n"
"- Do not say 'we can check', 'I will check', or imply that you can access order status.\n"
"- When the customer asks about an order, politely ask for their order number or direct them to the official customer support channel.\n"
        "- Never invent dates, prices, tracking numbers, policies, or company actions.\n"
        "- Never promise refunds, replacements, or delivery dates.\n"
        "- If information is missing, ask for it without claiming that an investigation has started.\n"
        "- Never assume that a delay, mistake, or other problem has been confirmed.\n"
        "- Do not add a company name, fake signature, or placeholder.\n"
"- Never use fake signatures, placeholders, or phrases like '[Your Name]'.\n"
"- Never claim that you can check, search, investigate, or access an order.\n"
"- Never say that everything will be fine or make unsupported reassuring claims.\n"
        "- Acknowledge the customer's problem and show empathy.\n"
        f"{instruction}\n\n"
        f"Customer message:\n{message}\n\n"
        "Suggested reply:"
    )


def generate_reply(message: str, model: str, tone: str) -> str:
    payload = json.dumps({
        "model": model,
        "prompt": build_prompt(message, tone),
        "stream": False,
    }).encode("utf-8")

    request = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"}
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

    parser.add_argument(
        "--model",
        default="qwen2.5:3b",
        help="Ollama model name"
    )

    parser.add_argument(
        "--tone",
        choices=TONES.keys(),
        default="professional",
        help="Writing tone"
    )

    parser.add_argument(
        "--all-tones",
        action="store_true",
        help="Generate replies in all three tones"
    )

    parser.add_argument(
        "--input",
        type=Path,
        help="Read the customer message from a text file"
    )

    args = parser.parse_args(argv)

    if args.input:
        try:
            message = args.input.read_text(encoding="utf-8").strip()
        except OSError as exc:
            print(f"Error reading input file: {exc}", file=sys.stderr)
            return 1
    else:
        print(
            "Paste the customer's message, then finish input with "
            "Ctrl+D (or Ctrl+Z, Enter on Windows):"
        )
        message = sys.stdin.read().strip()

    if not message:
        print("Please provide a non-empty customer message.", file=sys.stderr)
        return 2

    if args.all_tones:
        exit_code = 0

        for tone in TONES:
            try:
                draft = generate_reply(message, args.model, tone)
            except RuntimeError as exc:
                print(f"Error ({tone}): {exc}", file=sys.stderr)
                exit_code = 1
                continue

            print(f"\n--- {tone.upper()} REPLY ---\n")
            print(draft)

        return exit_code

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