# LeadReply

LeadReply is an open-source command-line tool that helps customer support teams draft replies using a local AI model.

It uses Ollama to generate responses and includes validation checks to flag potentially unsupported claims.

## Features

- Generate customer support reply drafts.
- Support for English and French.
- Three writing tones: professional, friendly, and concise.
- Generate replies in all three tones.
- Validate drafts for potentially unsupported claims.
- Retry generation when a draft contains detected issues.
- Run locally using Ollama.

## Requirements

- Python 3.10 or newer.
- Ollama installed and running.
- A compatible Ollama model.

## Installation

Clone the repository:

```bash
git clone https://github.com/yanischorfi09-bit/leadreply.git
cd leadreply
```

Install LeadReply:

```bash
python -m pip install -e ".[dev]"
```

Download the default model:

```bash
ollama pull qwen3:8b
```

## Usage

Start LeadReply:

```bash
python -m leadreply.cli
```

Choose a tone:

```bash
python -m leadreply.cli --tone friendly
```

Generate all three tones:

```bash
python -m leadreply.cli --all-tones
```

Read a message from a file:

```bash
python -m leadreply.cli --input message.txt
```

Choose another model:

```bash
python -m leadreply.cli --model qwen2.5:3b
```

## Development

Run the test suite:

```bash
python -m pytest
```

## Limitations

LeadReply is currently a command-line drafting tool.

It does not:
- Send messages automatically.
- Connect to Gmail, Shopify, or WhatsApp.
- Retrieve or verify real order information.
- Guarantee factually correct AI responses.

Validation checks can detect some risky claims, but they cannot guarantee that every response is safe or accurate.

Always review drafts before sending.

## Privacy

Customer messages are sent to the Ollama service running on your computer.

LeadReply does not include built-in analytics, telemetry, or automatic message sending.

## License

MIT License. See [LICENSE](LICENSE).
