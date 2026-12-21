# Cold Outreach Personaliser

## Master instructions

Read this file before changing the project. Follow the user's current request and preserve existing work.

### Problem statement

Sales teams need to prepare relevant outreach drafts from supplied prospect and sender information. The application produces editable drafts, follow-ups and evidence, supports CSV batches, and saves user-owned records. It never sends email automatically.

### Required rules

- Every function, method, callback and component must contain at most 60 physical lines, including its signature and closing line. Split longer functions by responsibility. Do not compress statements to evade the limit.
- Handle validation, authentication, provider, database and network errors explicitly. Return safe messages and preserve user input and completed work.
- Retry only transient failures with bounded backoff. Provider fallback must be explicitly selected by the user and disclose the actual provider. Never retry unsafe writes blindly.
- n8n is optional. When integrating it, use an error workflow, sanitize error data, avoid secrets in payloads and require idempotency before retrying actions. Document any credentials configured outside Git.
- Add focused tests for normal behavior, invalid input, failure, fallback and ownership. Run relevant checks before merging and report actual results.
- Use meaningful commits with actual timestamps. Keep history chronological and never rewrite dates to imply work occurred earlier. Review the diff before committing.
- Never track or push environment files, credentials, private CSVs, local databases, caches, dependency folders or build output. Keep configuration names and setup instructions in documentation.
- Work on `feature`, verify each change, and merge to `main` through a pull request when authorized. Keep both branches in sync after merging.

### Current plan

1. Audit tracked files and function lengths. Remove environment files from tracking while preserving local copies.
2. Split functions over 60 lines and add a repeatable check to CI.
3. Verify error handling, fallback and batch failure paths with focused tests.
4. Provide a safe optional n8n error workflow and document setup and limitations.
5. Update the README problem statement and setup guidance. Run tests, lint and build, then review the commit history and tracked files before publishing.

## Project Instructions

- Build a professional AI-assisted outreach platform with the approved Next.js, FastAPI and Supabase target architecture. The existing Streamlit app is a prototype and must be preserved until feature parity is reached.
- Use PEP 8, type hints, focused functions, and useful docstrings.
- Keep API keys in environment variables and never commit the real `.env` file.
- Handle empty profiles, malformed input, API failures, rate limits, invalid CSV files,
  missing CSV columns, and partial batch failures.
- Preserve successfully processed batch records when an individual record fails.
- Write focused automated tests with Pytest.
- Do not implement or fabricate AI output until the application setup is complete.
