# LeadReply

A small, open-source Python tool that turns a lead's message into a clear, professional reply draft using a local Ollama model.

LeadReply is designed for freelancers, student founders, and small businesses that want to speed up repetitive customer communication without sending messages automatically.

## Features

- Reads a lead message from the terminal or a text file.
- Uses a locally running Ollama model to draft a reply.
- Lets you choose the tone (professional, friendly, concise).
- Prints a draft for review; it never sends emails or contacts anyone.
- Includes basic tests and clear setup instructions.

## Requirements

- Python 3.10+
- [Ollama](https://ollama.com/) installed and running
- A model downloaded in Ollama, for example `llama3.2`

## Setup

```bash
git clone https://github.com/YOUR-USERNAME/leadreply.git
cd leadreply
python -m venv .venv
```

Activate the environment:

**Windows**
```powershell
.venv\Scripts\activate
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install the project:

```bash
pip install -e .
ollama pull llama3.2
```

## Usage

Start Ollama, then run:

```bash
leadreply --model llama3.2 --tone professional
```

Paste the customer's message and press `Ctrl+D` (macOS/Linux) or `Ctrl+Z`, then Enter (Windows).

You can also provide a text file:

```bash
leadreply --input message.txt --tone friendly
```

The generated response is a draft. Check it before copying or sending it.

## Configuration

- `--model`: Ollama model name (default: `llama3.2`)
- `--tone`: `professional`, `friendly`, or `concise`
- `--input`: optional path to a text file

Ollama's local API is expected at `http://localhost:11434`. No cloud API key is required.

## Development

```bash
pip install -e ".[dev]"
pytest
```

## Privacy

Your message is sent to the Ollama service running on your own computer. LeadReply does not include analytics, telemetry, email access, or automatic sending.

## Contributing

Issues and pull requests are welcome. Please include tests for bug fixes and new features.

## License

MIT. See [LICENSE](LICENSE).
