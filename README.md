# Cold Outreach Personaliser

An AI-assisted workspace for drafting and reviewing business outreach from supplied prospect information. It generates drafts and does not send email.

## Problem statement

Preparing relevant outreach for many prospects takes time and makes it easy to repeat generic messages. This workspace helps users turn supplied facts and a sender's offer into editable drafts, review the evidence and handle CSV batches while retaining successful results.

## Features

- Supabase password and Google sign-in
- Individual drafts using OpenAI, Mistral, Groq or Gemini
- Editable subjects, messages and follow-ups with evidence and missing information
- Saved history, revision comparison, quality checks and text export
- CSV preview, column mapping, duplicate detection and batch export
- Per-user brand settings and optional use during generation

## Local setup

Install Python 3.12 and Node.js 22. From the repository root, create a virtual environment and install dependencies.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
cd frontend
npm ci
```

Create a local root `.env` yourself with at least one provider API key, `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY`. Apply the SQL migrations in `supabase/migrations` to your Supabase project. Enable the email provider and, if desired, Google OAuth in Supabase. Configure the site URL and allow the frontend callback URL ending in `/auth/callback`.

Create `frontend/.env.local` with the following public configuration and backend address.

```text
NEXT_PUBLIC_SUPABASE_URL=https://YOUR_PROJECT.supabase.co
NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=YOUR_PUBLISHABLE_KEY
BACKEND_URL=http://127.0.0.1:8000
N8N_EMAIL_WEBHOOK_URL=
N8N_EMAIL_WEBHOOK_SECRET=
```

Start both development servers from the repository root with one command:

```powershell
npm run dev
```

This starts FastAPI at `http://localhost:8000` and Next.js at `http://localhost:3000`. Start just one service with `npm run dev:backend` or `npm run dev:frontend`. The root `package.json` coordinates both apps; the backend still uses the Python virtual environment and `requirements.txt`, and the frontend keeps its own `package.json` for Next.js dependencies.

Install frontend dependencies once with `npm ci --prefix frontend`.

Open `http://localhost:3000`. Provider selection uses the configured server keys and models. A selected provider must be configured before generation. Email sending is optional: import and configure `automation/n8n/send-email-workflow.json`, set its SMTP credential and sender, activate it, then set both n8n values in `frontend/.env.local`. The app sends only when the user enters a recipient and clicks **Send email**.

## Verification

```powershell
.\.venv\Scripts\python.exe -m pytest -q
cd frontend
npm run lint
npm run build
```

GitHub Actions runs the Python tests, frontend lint and production build. Live provider and Supabase checks require your own configured test project.

Run `python scripts/check_function_lengths.py` from the root and `npm run check:lengths` from `frontend` to check the 60 line function limit. Run `npm test` in `frontend` for Vitest. An optional n8n error workflow is documented in `automation/n8n/README.md`.

Review actual commit timestamps with `git log --format="%h %aI %s"`. Commits retain their original dates when merged.

## Deployment

Deploy the frontend to Vercel and the FastAPI service to Render using the same environment variables. Set `BACKEND_URL` to the HTTPS backend address, configure the frontend origin in backend `CORS_ORIGINS`, and update Supabase redirect URLs. Apply migrations before enabling user traffic.

## Limits and security

CSV processing currently runs in the request and is limited to 50 rows and 1 MB. A server restart can interrupt processing. Supabase row policies and the verified user token restrict access to user data. Keep provider keys and database credentials on the server and never commit `.env` or private prospect files. Rotate any credentials previously exposed.
