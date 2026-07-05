# ScriptHost ⚡

[![GitHub Stars](https://img.shields.io/github/stars/albatrossSKY/scripthost?style=social)](https://github.com/albatrossSKY/scripthost)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)

**Instant Web API, UI, and Chatbots from a Single Python Script.**

To share a simple helper Python script (a scraper, a data script, or an image compressor) with non-technical team members or run it remotely, you usually have to write a custom frontend, construct FastAPI routes, or build Discord/Slack bots. 

**ScriptHost** handles all of this instantly with a single command. It inspects your script's functions, type annotations, and docstrings to automatically generate a local Web Playground, a REST API with Swagger documentation, and a Slack Command webhook receiver.

---

## Key Features

- **⚡ Zero Configuration**: Run `scripthost my_script.py` and instantly start hosting. No boilerplate code.
- **🎨 Glassmorphic Web UI**: A dynamically rendered dark-theme single-page application with customized inputs:
  - Drag-and-drop **file upload zones** for files/images.
  - Interactive **slider controls** for numerical arguments.
  - Sleek **toggle switches** for boolean settings.
  - Dropdown **selectors** for literal/enum choices.
- **📖 Fully Documented REST API**: Generates a standard FastAPI backend with automatic OpenAPI specifications at `/docs`.
- **💬 Slack Chatbot Webhook**: Receives and processes Slack Slash Command payloads (`/scripthost`), returning formatted console logs and results back to Slack channels.
- **📟 Real-Time Output Console**: Combines and displays captured stdout and stderr in a custom web terminal emulator.
- **📊 Rich Result Renderers**: Automatically displays image file responses, constructs grid tables for arrays of dicts, and shows collapsible tree views for JSON outputs.
- **🔌 Auto-Port Discovery**: Scans local ports and auto-binds to the next available address if the requested port is occupied.

---

## Installation

```bash
# Clone the repository
git clone https://github.com/albatrossSKY/scripthost.git
cd scripthost

# Install locally in editable mode
pip install -e .
```

---

## Quick Start

### 1. Write a Standard Python Script
Write any normal python script with clean type hints and standard docstrings:

```python
# image_tool.py
from pathlib import Path

def optimize_image(img_file: Path, scale: float = 0.5) -> Path:
    """
    Optimizes and compresses an uploaded image file.
    
    Args:
        img_file: The input image to compress.
        scale: Resize factor (e.g. 0.5 to shrink dimensions by half).
    """
    print(f"Compressing {img_file.name} to scale {scale}...")
    
    # [Your image manipulation logic here]
    
    return output_path
```

### 2. Run ScriptHost
Launch the host command pointing to your script:

```bash
scripthost image_tool.py
```

ScriptHost dynamically parses the functions and spins up a local server. Your browser will automatically open:
```
============================================================
 [ScriptHost] v0.1.0 running on http://127.0.0.1:8000
============================================================
 * Script target : image_tool.py
 * Web Interface : http://127.0.0.1:8000/
 * Swagger API   : http://127.0.0.1:8000/docs
 * Slack Webhook : http://127.0.0.1:8000/api/slack/events
============================================================
```

- **Web Playground**: Open `http://127.0.0.1:8000/` to test, drag-and-drop files, adjust the scale slider, and click **Run**.
- **REST Endpoints**: Query `/api/run/optimize_image` directly via cURL or any backend service.

---

## Slack Integration Setup

To run your Python script's functions directly from any Slack channel:

1. Expose your local ScriptHost server using `ngrok` or `localtunnel` (e.g., `ngrok http 8000`).
2. Go to your **Slack App Settings** and create a new Slash Command (e.g., `/scripthost`).
3. Set the **Request URL** to: `https://your-public-url.ngrok-free.app/api/slack/events`
4. Save changes and install the app to your workspace.
5. In any channel, run:
   ```slack
   /scripthost optimize_image img_file=http://example.com/photo.jpg scale=0.3
   ```
   ScriptHost will download the file, execute the script, capture stdout prints, and post the output logs and results back to your channel.

---

## Architecture & Code Map

```
scripthost/
├── analyzer.py   # Uses AST and Reflection (inspect) to map signatures
├── runner.py     # Captures stdout/stderr logs and resolves temp files
├── server.py     # Dynamic FastAPI builder registering run & webhook endpoints
├── cli.py        # Args parser, port finder, and Uvicorn orchestrator
└── static/       # HTML, JS, and CSS files serving the Playground UI
```

---

## Running Tests

ScriptHost includes a full test suite built on top of `pytest` and `fastapi.testclient`:

```bash
python -m pytest
```

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
