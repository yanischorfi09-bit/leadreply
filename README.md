# \# LeadReply

# 

# \*\*LeadReply\*\* is an open-source Python tool that generates customer support reply drafts using a locally running Ollama model.

# 

# It helps freelancers, independent developers, and small businesses write clear and professional customer responses without automatically sending messages or accessing customer accounts.

# 

# \## Features

# 

# \- Generate customer reply drafts using a local AI model.

# \- Support for professional, friendly, and concise tones.

# \- Generate all three tone variations with `--all-tones`.

# \- Read customer messages from the terminal or a text file.

# \- Follow instructions designed to reduce invented information and unsupported promises.

# \- No automatic email sending or external customer account access.

# \- No cloud API key required.

# 

# \## Requirements

# 

# \- Python 3.10+

# \- \[Ollama](https://ollama.com/) installed and running.

# \- A downloaded Ollama model, such as `qwen2.5:3b`.

# 

# \## Installation

# 

# Clone the repository:

# 

# ```bash

# git clone https://github.com/yanischorfi09-bit/leadreply.git

# cd leadreply

# ```

# 

# Create a virtual environment:

# 

# ```bash

# python -m venv .venv

# ```

# 

# Activate it:

# 

# \*\*Windows:\*\*

# 

# ```powershell

# .venv\\Scripts\\activate

# ```

# 

# \*\*macOS / Linux:\*\*

# 

# ```bash

# source .venv/bin/activate

# ```

# 

# Install LeadReply:

# 

# ```bash

# python -m pip install -e .

# ```

# 

# Download the default model:

# 

# ```bash

# ollama pull qwen2.5:3b

# ```

# 

# \## Usage

# 

# Start Ollama before running LeadReply.

# 

# \### Generate a professional reply

# 

# ```bash

# python -m leadreply.cli

# ```

# 

# Paste the customer's message and press `Ctrl+Z`, then Enter on Windows, or `Ctrl+D` on macOS/Linux.

# 

# \### Choose a tone

# 

# ```bash

# python -m leadreply.cli --tone friendly

# ```

# 

# Available tones:

# 

# \- `professional`

# \- `friendly`

# \- `concise`

# 

# \### Generate all three variations

# 

# ```bash

# python -m leadreply.cli --all-tones

# ```

# 

# \### Use a text file as input

# 

# ```bash

# python -m leadreply.cli --input message.txt --tone professional

# ```

# 

# \### Choose another Ollama model

# 

# ```bash

# python -m leadreply.cli --model llama3.2

# ```

# 

# \## Reliability

# 

# LeadReply uses prompt instructions designed to:

# 

# \- Avoid inventing order information, prices, dates, or company actions.

# \- Avoid claiming that an order has been checked or processed.

# \- Avoid promising refunds, replacements, or delivery dates.

# \- Avoid fake signatures and unsupported claims.

# \- Ask customers for missing information when necessary.

# 

# AI-generated responses can still contain mistakes. Always review the draft before using it.

# 

# \## Configuration

# 

# | Option | Description |

# |---|---|

# | `--model` | Ollama model name (default: `qwen2.5:3b`) |

# | `--tone` | Response tone: professional, friendly, or concise |

# | `--all-tones` | Generate replies in all three tones |

# | `--input` | Read a customer message from a text file |

# 

# Ollama's local API is expected at `http://localhost:11434`.

# 

# \## Development

# 

# Install development dependencies:

# 

# ```bash

# python -m pip install -e ".\[dev]"

# ```

# 

# Run the tests:

# 

# ```bash

# python -m pytest

# ```

# 

# Contributions, bug reports, and feature suggestions are welcome.

# 

# \## Privacy

# 

# Customer messages are sent to the Ollama service running on your own computer.

# 

# LeadReply does not include analytics, telemetry, email access, or automatic message sending.

# 

# \## License

# 

# MIT License. See \[LICENSE](LICENSE).

