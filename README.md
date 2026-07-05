# ScriptHost ⚡

Instant Web API, UI, and Chatbots from a Single Python Script.

## Installation

```bash
pip install -e .
```

## Usage

```bash
scripthost my_script.py
```

It dynamically inspects your script's functions, type hints, and docstrings and generates:
- A beautiful local Web UI with form fields matching function parameters.
- A fully documented REST API (under `/docs` and `/redoc`).
- A webhook handler for Slack Slash commands.
