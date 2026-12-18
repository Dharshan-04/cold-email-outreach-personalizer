"""Prompt construction for outreach generation and rewriting."""

from __future__ import annotations

from modules.profile_parser import ProspectProfile


def build_generation_prompt(
    profile: ProspectProfile,
    tone: str,
    goal: str,
) -> str:
    """Build a concise prompt that requests structured JSON."""

    missing = ", ".join(profile.missing_fields()) or "none"
    return f"""Create a personalised cold outreach email.

Prospect profile:
{profile.display_text()}

Missing core fields: {missing}
Desired tone: {tone}
Outreach goal: {goal}

Requirements:
- Do not invent companies, results, metrics, relationships, or personal facts.
- Use only facts supplied in the prospect profile.
- If information is missing, use a neutral and relevant opening.
- Write a natural email, not a template with placeholders.
- Keep the initial email between 90 and 180 words.
- Write one follow-up of 40 to 80 words.
- Return valid JSON with exactly these keys:
  subject, email_body, follow_up

Return only JSON. Do not wrap it in Markdown."""


def build_rewrite_prompt(email_text: str, tone: str, instructions: str) -> str:
    """Build a prompt for rewriting an existing email."""

    return f"""Rewrite the following cold outreach email.

Tone: {tone}
Additional instructions: {instructions or "Make it clearer and more natural."}

Preserve factual claims. Do not add invented information.
Keep the subject line if there is one.
Return plain text only.

Original email:
{email_text.strip()}"""


def build_subject_prompt(profile: ProspectProfile, tone: str, goal: str) -> str:
    """Build a prompt for subject-line alternatives."""

    return f"""Return 5 concise subject lines for this cold outreach.

Prospect:
{profile.display_text()}
Tone: {tone}
Goal: {goal}

Do not invent facts. Return one subject line per line and no numbering."""
