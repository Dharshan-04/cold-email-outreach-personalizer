# Cold Outreach Personaliser

An AI-assisted cold-outreach drafting platform that accepts prospect and sender context, then generates editable subject lines, email bodies and follow-up messages.

## Implementation status

Implemented:
- Streamlit prototype with individual, CSV, rewrite and lightweight quality workflows.
- Provider migration for OpenAI, Mistral, Groq and Gemini.
- FastAPI health, provider catalog and generation endpoints.
- Next.js MVP workspace for generation and provider selection.
- Python tests for parsing, prompt construction, validation and FastAPI health.

Not yet implemented:
- Supabase Auth/PostgreSQL and RLS.
- Durable batch jobs and persistence.
- Frontend authentication and protected routes.
- Rewrite and quality API endpoints.
- Production deployment configuration.

## Run locally

Prerequisites:
- Python 3.11+
- Node.js LTS

```powershell
cd "D:\cold email project\cold-outreach-personaliser"

# Backend
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000

# Streamlit prototype (second terminal)
.\.venv\Scripts\python.exe -m streamlit run app.py

# Next.js frontend (third terminal)
cd frontend
$env:Path='C:\Program Files\nodejs;' + $env:Path
npm.cmd run dev -- --hostname 127.0.0.1 --port 3000
```

## Environment

Copy `.env.example` to `.env` and configure at least one approved provider:

- `OPENAI_API_KEY`
- `MISTRAL_API_KEY`
- `GROQ_API_KEY`
- `GEMINI_API_KEY`
- `AI_PROVIDER`: `openai`, `mistral`, `groq`, or `gemini`

Model overrides are available with `OPENAI_MODEL`, `MISTRAL_MODEL`, `GROQ_MODEL`, and `GEMINI_MODEL`.

Claude/Anthropic is not part of this project.

## Testing

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

```powershell
cd frontend
npm.cmd run build
npm.cmd run lint
```

## Security

Live-looking provider credentials must be considered exposed. They have been removed from the local `.env`, but rotate the original provider keys at their provider consoles. Never commit `.env`, private CSV files, or generated exports.
