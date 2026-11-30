# PromptWiseAI

> Turn a rough question into a clear, structured prompt—ready to use with ChatGPT, Gemini, Claude, or another AI assistant.

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![License](https://img.shields.io/badge/License-Not%20specified-lightgrey)](#license)

PromptWiseAI is a local-first prompt studio for students and learners. It adds context, structure, and output instructions to a short request, evaluates prompt quality, and stores useful results in local history.

The current optimizer is **template-based and runs locally**. It does not send prompts to or call an external LLM and does not require an API key.

## Table of contents

- [What you can do](#what-you-can-do)
- [How it works](#how-it-works)
- [Quick start](#quick-start)
- [Using the app](#using-the-app)
- [Example](#example)
- [API reference](#api-reference)
- [Configuration](#configuration)
- [Project structure](#project-structure)
- [Testing](#testing)
- [Deployment](#deployment)
- [Privacy and data](#privacy-and-data)
- [Troubleshooting](#troubleshooting)
- [License](#license)

## What you can do

- **Improve a prompt:** Convert a short or vague request into a focused prompt with role, task, audience, requirements, and format.
- **Choose a learning level:** Beginner, Intermediate, Advanced, or Exam Prep.
- **Choose an output style:** Step-by-step guide, revision notes, examples and practice, or code with a walkthrough.
- **Detect a subject automatically:** Use Auto-Detect or select General, Education, Coding, AI/ML, Business, or Research.
- **Check quality:** Compare original and optimized prompt scores and review improvement suggestions.
- **Keep prompt history:** Save, reopen, copy, or delete results in a local SQLite database.
- **Browse API documentation:** Use Swagger UI at `/docs` or the OpenAPI schema at `/openapi.json`.
- **Switch themes:** Choose light or dark mode.

## How it works

```text
Your prompt + domain + level + format
                |
                v
  Rule-based analysis and domain detection
                |
                v
  Local templates, datasets, and quality checks
                |
                v
 Optimized prompt + score + suggestions
                |
                v
       Optional SQLite history
```

1. The browser sends your request to the FastAPI backend.
2. The backend detects or resolves the subject domain.
3. It analyzes the original prompt and builds a structured version from local templates and JSON guidance.
4. It calculates quality scores and generates targeted suggestions.
5. It optionally saves the result to SQLite.
6. The frontend displays the result and refreshes your history.

## Quick start

### Prerequisites

- Python 3.10 or newer
- `pip`
- A modern web browser

### Windows PowerShell

```powershell
git clone https://github.com/kavyareddy-cmd/promptwiseai.git
cd promptwiseai

py -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

Open <http://127.0.0.1:8000>.

If PowerShell blocks virtual-environment activation:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload
```

### macOS or Linux

```bash
git clone https://github.com/kavyareddy-cmd/promptwiseai.git
cd promptwiseai

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

Open <http://127.0.0.1:8000>.

> The requirements include optional model-training packages such as PyTorch and Transformers. Installation can take several minutes and require substantial disk space even if you only use the web app.

## Using the app

1. Open **Prompt Studio**.
2. Enter a rough question or topic.
3. Choose **Auto-Detect** or a subject domain.
4. Select a study level and preferred output format.
5. Click **Optimize Prompt** or press <kbd>Ctrl</kbd>+<kbd>Enter</kbd>.
6. Review the quality scores and suggestions.
7. Click **Copy prompt**, then paste it into your preferred AI assistant.

Use **Prompt History** to reopen or delete previous results. Use **Student Guide** for practical prompt-writing tips.

## Example

**Your input**

```text
Explain cloud computing
```

**Selected options**

- Domain: Education
- Level: Beginner
- Format: Step-by-step Guide

**The app produces a structured prompt containing**

- the role and goal of the answer
- the target audience and learning level
- a clear scope and set of requirements
- real-world example requests
- an organized, step-by-step output format
- a quality score and suggestions for the original request

## API reference

FastAPI provides interactive documentation at:

- Swagger UI: <http://127.0.0.1:8000/docs>
- OpenAPI JSON: <http://127.0.0.1:8000/openapi.json>

### Optimize a prompt

```http
POST /optimize
Content-Type: application/json
```

```json
{
  "prompt": "Explain cloud computing service models with real-world examples for my exam.",
  "domain": "Education",
  "student_level": "Beginner",
  "output_style": "Step-by-step Guide",
  "save_to_history": true
}
```

Example response fields:

```json
{
  "original_prompt": "Explain cloud computing service models with real-world examples for my exam.",
  "optimized_prompt": "...",
  "domain": "Education",
  "detected_domain": "Education",
  "score": 88,
  "original_score": 58,
  "optimized_score": 88,
  "improvement": 30,
  "suggestions": []
}
```

### Supported values

| Option | Values |
| --- | --- |
| Domain | `Auto`, `General`, `Education`, `Coding`, `AI/ML`, `Business`, `Research` |
| Study level | `Beginner`, `Intermediate`, `Advanced`, `Exam Prep` |
| Output style | `Step-by-step Guide`, `Bullet Revision Notes`, `Examples & Practice`, `Code + Walkthrough` |

### Core endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/` | Serve the web interface |
| `GET` | `/health` | Check application health |
| `GET` | `/api/info` | Get basic application information |
| `POST` | `/optimize` | Analyze, optimize, score, and optionally save a prompt |
| `POST` | `/detect-domain` | Detect the likely subject domain |
| `POST` | `/evaluate` | Run structural quality checks |
| `GET` | `/history` | List saved optimizations |
| `DELETE` | `/history/{record_id}` | Delete one history record |
| `DELETE` | `/history` | Clear prompt history |

### Maritime demo endpoint

`POST /api/analyze` is a separate demonstration route that accepts optional SAR, optical, or AIS uploads and returns synthetic vessel detections. It is not part of the PromptWiseAI prompt workflow and does not perform real maritime analysis.

## Configuration

### Database location

By default, PromptWiseAI stores history in `prompwise_history.db` at the project root.

Set `DATABASE_PATH` to use a custom SQLite file:

**PowerShell**

```powershell
$env:DATABASE_PATH = "C:\data\promptwise.db"
python -m uvicorn backend.main:app
```

**macOS/Linux**

```bash
export DATABASE_PATH="$PWD/data/promptwise.db"
python -m uvicorn backend.main:app
```

The database schema is created automatically at startup.

### Optional environment variables

| Variable | Purpose |
| --- | --- |
| `DATABASE_PATH` | Override the SQLite database file location |
| `OPENAI_API_KEY` | Read by the optional LLM service module; the current optimizer does not use it |
| `VERCEL` | Automatically switches the default database location to `/tmp/app.db` on Vercel |

## Project structure

```text
.
├── backend/
│   ├── api/          # FastAPI route handlers
│   ├── core/         # Domain detection, optimization, analysis, scoring
│   ├── database/     # SQLite connection and history operations
│   ├── schemas/      # Pydantic request and response models
│   ├── services/     # Retrieval and evaluation helpers
│   └── main.py       # Application setup and frontend hosting
├── datasets/         # Local domain guidance data
├── frontend/
│   ├── index.html    # Prompt Studio, history, and guide views
│   ├── styles.css    # Interface and responsive styles
│   └── app.js        # Browser behavior and API calls
├── tests/            # Unit and API tests
├── training/         # Optional data preparation and model utilities
├── pyproject.toml    # Python project metadata and Vercel entry point
└── requirements.txt  # Runtime and test dependencies
```

The files under `training/` are separate utilities. They do not control the current prompt optimization behavior.

## Testing

Run the test suite from the project root:

```powershell
python -m pytest tests -q
```

Run a smaller test file while developing:

```powershell
python -m pytest tests/test_api.py -q
```

The tests cover frontend routes, health checks, optimization, domain detection, history operations, scoring, and database startup failure handling.

## Deployment

### FastAPI server

```powershell
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

### Vercel

The project includes:

```toml
[tool.vercel]
entrypoint = "backend.main:app"
```

For a public deployment, add appropriate authentication and data controls. SQLite is not a durable shared database for serverless platforms:

- Vercel uses `/tmp/app.db` by default.
- The `/tmp` directory is ephemeral.
- History may disappear when a function instance restarts or is replaced.
- Use a hosted database or persistent storage for production history.

Before exposing the app publicly, consider CORS restrictions, authentication, rate limiting, HTTPS, request limits, logging, and database backups.

## Privacy and data

- Prompt history is stored locally in SQLite by default.
- The prompt optimizer does not send your text to an external LLM.
- No OpenAI key is required for the current optimizer.
- Clear history from the interface or with `DELETE /history` before sharing a machine or database.
- Back up `prompwise_history.db` if you want to preserve its contents.

## Troubleshooting

### `uvicorn` is not recognized

Activate the virtual environment, or call Python through it directly:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload
```

### Port 8000 is already in use

Run on another port:

```powershell
python -m uvicorn backend.main:app --reload --port 8001
```

Then open <http://127.0.0.1:8001>.

### PowerShell does not allow script activation

Use:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Or skip activation and use `.venv\Scripts\python.exe` for commands.

### The browser says the API is offline

Make sure the FastAPI process is running and open <http://127.0.0.1:8000/health>. It should return:

```json
{"status":"ok"}
```

### History is missing

Check `DATABASE_PATH` and verify which database file the server is using. The app can start without a database, but history routes may be unavailable until SQLite is writable.

## License

No license file or license declaration is currently included in this repository. Add an explicit license before redistributing or publishing the project.
