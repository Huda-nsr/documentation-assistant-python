# Documentation Assistant (Python / FastAPI)

Turn messy meeting or interview notes into a clean, structured document — and export it to **Word** or **PDF** in one click.

What makes it different: it runs entirely on your own machine using a **local [Ollama](https://ollama.com) model**. No API key, no cloud, no usage cost — and your notes never leave your computer. That makes it safe for confidential meetings where sending text to a third-party AI service isn't an option.

> **Why I built it:** most note-summarizing tools send your text to a cloud API. For sensitive meetings that's a non-starter. This does the same job locally, so privacy is the default, not a paid add-on.

This is the **Python / FastAPI** implementation. (A Node/Express version also exists.)

---

## Screenshot

<!-- Add a screenshot of the running app and save it as docs/screenshot.png -->
![Documentation Assistant](docs/screenshot.png)

---

## What it does

Paste raw notes, choose a document type / audience / tone, and generate a consistent record with these sections:

- **Executive Summary**
- **Discussion**
- **Decisions Made**
- **Action Items** — with the owner and due date kept intact
- **Next Steps**
- **Upcoming Meetings & Deadlines**
- **Concerns**
- **Items Requiring Clarification**

The prompt is deliberately tuned to **preserve dates, numbers, names, and owners exactly as written**, to reorganize rather than invent, and to never upgrade a proposal into a firm decision. Anything genuinely unclear is flagged under *Items Requiring Clarification* instead of being guessed at. Empty sections are dropped rather than padded.

## Features

- 🔒 **100% local** — powered by Ollama, no API key, no data leaves your machine
- 🎛️ **Document type / Audience / Tone** controls to steer the wording (never the facts)
- 📄 **One-click export** to Word (`.docx`) and `.pdf`
- 🧠 **Structured output** via JSON mode for reliable, repeatable formatting
- ✍️ **Fact-preserving prompt** that protects dates, figures, and owners
- ⚡ **FastAPI** backend with a clean, dependency-light front end (no build step)

## How it works

```
 Browser UI  ──POST /api/transform──►  FastAPI  ──►  Ollama (local model)
     ▲                                     │                  │
     │      structured JSON document ◄──────┘  ◄── JSON mode ──┘
     │
     └──POST /api/export/docx | pdf──►  python-docx / reportlab  ──►  file download
```

## Tech stack

- **Python 3.9+** with **FastAPI** + **Uvicorn** — server and API
- **Ollama** (`qwen2.5:7b` by default) — local language model
- **requests** — talks to Ollama
- **python-docx** — Word export
- **reportlab** — PDF export
- **Vanilla HTML/CSS/JS** — no front-end framework

## Getting started

### Prerequisites

- [Python](https://www.python.org/downloads/) 3.9 or newer
- [Ollama](https://ollama.com/download) installed and running
- The model pulled locally:
  ```bash
  ollama pull qwen2.5:7b
  ```

### Install and run

```bash
# 1. Clone
git clone https://github.com/<your-username>/documentation-assistant.git
cd documentation-assistant

# 2. Create a virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional) copy the example config
cp .env.example .env

# 5. Make sure Ollama is running, then start the app
python main.py
```

Open **http://localhost:3000** and paste some notes. Click **Load sample** to try it instantly.

## Configuration

Optional — defaults work out of the box. Set these in a `.env` file:

| Variable       | Default                  | Description                     |
| -------------- | ------------------------ | ------------------------------- |
| `OLLAMA_MODEL` | `qwen2.5:7b`             | Which local Ollama model to use |
| `OLLAMA_URL`   | `http://localhost:11434` | Where Ollama is listening       |
| `PORT`         | `3000`                   | Port the web app runs on        |

## API

| Method | Endpoint           | Body                                             | Returns                     |
| ------ | ------------------ | ------------------------------------------------ | --------------------------- |
| `POST` | `/api/transform`   | `{ notes, docType?, audience?, tone?, title? }`  | `{ document }` (structured) |
| `POST` | `/api/export/docx` | `{ document }`                                   | `.docx` file                |
| `POST` | `/api/export/pdf`  | `{ document }`                                   | `.pdf` file                 |
| `GET`  | `/api/health`      | —                                                | model + status              |

Interactive API docs are available at `/docs` (FastAPI/Swagger UI).

## Project structure

```
documentation-assistant/
├── main.py               # FastAPI app + routes
├── app/
│   ├── prompt.py         # the fact-preserving prompt (type/audience/tone)
│   ├── ollama_client.py  # local model client (JSON mode)
│   ├── schema.py         # section order + normalization (shared)
│   ├── export_docx.py    # Word export (python-docx)
│   └── export_pdf.py     # PDF export (reportlab)
├── static/               # front-end (HTML/CSS/JS)
├── requirements.txt
├── .env.example
└── README.md
```

## License

[MIT](LICENSE) © Huda Alnasser
