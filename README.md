# PromptWiseAI

**Turn rough study questions into clear, structured prompts for AI.**

PromptWiseAI is a student-focused prompt studio. Enter a question or topic, choose a subject area, learning level, and response format, then get a ready-to-use prompt for tools such as ChatGPT, Gemini, or Claude. Optimizations can be saved in a local SQLite history.

## Features

- **Prompt Studio:** convert short or vague requests into structured prompts with role, task, audience, requirements, and output format.
- **Student-focused controls:** choose a subject domain, study level, and preferred answer style.
- **Domain detection and guidance:** identify common topics and add relevant guidance from the local JSON datasets.
- **Prompt quality feedback:** review quality scores and suggestions alongside the optimized prompt.
- **Prompt history:** revisit, copy, and delete saved optimizations.
- **Student Guide:** practical advice for writing useful AI requests.
- **Local-first storage:** saved history is kept in a SQLite database on the machine running the app.
- **API documentation:** explore and try the endpoints through FastAPI's Swagger UI.

## How it works

1. The browser sends the prompt and selected options to the FastAPI backend.
2. The backend detects or normalizes the subject domain and analyzes the original prompt.
3. Domain-specific instructions and any relevant local dataset guidance are assembled into a structured prompt.
4. The backend scores the result, generates suggestions, and saves the optimization to SQLite when requested.
5. The frontend displays the result and refreshes the saved history.

The current optimizer is **template- and rule-based**. It does not call an external LLM, and it does not require an API key. The generated prompt is intended to be used with the AI assistant of your choice.

## Quick start

### Requirements

- Python 3.10 or later
- `pip`

### Windows PowerShell

From the project directory:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). Interactive API documentation is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

If PowerShell prevents activation, you can run the app without activating the environment:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload
```

### macOS and Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

The requirements file includes the optional model-training stack as well as the web app dependencies, so the first installation may download substantial packages.

## Using the API

### Optimize a prompt

`POST /optimize`

```json
{
  "prompt": "Explain cloud computing service models with real-world examples for my exam.",
  "domain": "Education",
  "student_level": "Beginner",
  "output_style": "Step-by-step Guide",
  "save_to_history": true
}
```

Supported domains are `Auto`, `General`, `Education`, `Coding`, `AI/ML`, `Business`, and `Research`. Supported study levels are `Beginner`, `Intermediate`, `Advanced`, and `Exam Prep`. Supported output styles are `Step-by-step Guide`, `Bullet Revision Notes`, `Examples & Practice`, and `Code + Walkthrough`.

The response includes the optimized prompt, detected and selected domains, analysis, original and optimized scores, improvement, and suggestions.

### Other endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/` | Serve the PromptWiseAI frontend |
| `GET` | `/health` | Health check |
| `GET` | `/api/info` | Basic API information |
| `POST` | `/optimize` | Create and optionally save an optimized prompt |
| `POST` | `/detect-domain` | Detect the likely domain from a prompt |
| `POST` | `/evaluate` | Analyze prompt quality |
| `GET` | `/history` | List saved prompt optimizations |
| `DELETE` | `/history/{record_id}` | Delete one saved optimization |
| `DELETE` | `/history` | Clear saved history |
| `POST` | `/api/analyze` | Auxiliary maritime demo endpoint |

Interactive request and response schemas are available at `/docs`; the OpenAPI document is at `/openapi.json`.

> **Demo endpoint note:** `/api/analyze` is a separate maritime demonstration route. It returns synthetic detections and is not part of the student prompt workflow or a real satellite/AIS analysis system.

## Architecture

```text
.
├── backend/
│   ├── api/          # FastAPI route handlers
│   ├── core/         # Domain detection, prompt construction, analysis, scoring
│   ├── database/     # SQLite connection, schema initialization, history operations
│   ├── schemas/      # Pydantic request and response models
│   ├── services/     # Dataset retrieval and evaluation helpers
│   └── main.py       # FastAPI app, lifecycle, static frontend, route registration
├── datasets/         # Local domain-specific guidance JSON files
├── frontend/
│   ├── index.html    # Prompt Studio, history, and student guide views
│   ├── styles.css    # Responsive interface styling
│   └── app.js        # Browser interactions and API integration
├── tests/            # Pytest unit and API tests
├── training/         # Optional dataset preparation, model training, and evaluation
└── requirements.txt
```

### Main components

- **Frontend:** static HTML, CSS, and vanilla JavaScript served by FastAPI.
- **API:** FastAPI endpoints validate requests with Pydantic and return JSON responses.
- **Prompt engine:** domain-specific templates, keyword-based domain detection, rule-based quality analysis, and local dataset retrieval.
- **Persistence:** SQLite history is initialized at application startup and stored in `prompwise_history.db` locally. On Vercel it uses `/tmp/app.db` by default; `DATABASE_PATH` can override either location. Vercel's `/tmp` storage is ephemeral and may be cleared between function instances, so it is not suitable for durable production history.
- **Training utilities:** scripts for preparing JSON data and fine-tuning/evaluating a sequence-to-sequence model. These are separate from the current rule-based runtime optimizer.

## Tests

Install the requirements, then run:

```powershell
python -m pytest tests -q
```

Or, from an activated virtual environment on macOS/Linux:

```bash
python -m pytest tests -q
```

## Development notes

- Run the server from the project root so Python can import the `backend` package.
- The database is local application data. Back it up before deleting it if you want to retain saved history.
- For durable saved history on Vercel, configure a hosted database instead of relying on the temporary SQLite file.
- The app is configured for local development. Before exposing it publicly, review CORS, authentication, rate limiting, and deployment settings.
- No external LLM credentials are needed for the current optimizer.

