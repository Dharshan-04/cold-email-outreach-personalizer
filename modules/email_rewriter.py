"""Rewrite generated outreach using the configured AI provider."""

from __future__ import annotations

from config.settings import Settings
from modules.ai_generator import generate_text
from modules.prompt_builder import build_rewrite_prompt


def rewrite_email(
    settings: Settings,
    email_text: str,
    tone: str,
    instructions: str = "",
) -> str:
    """Rewrite an email while preserving its factual claims."""

    if not email_text.strip():
        raise ValueError("Enter an email to rewrite.")
    prompt = build_rewrite_prompt(email_text, tone, instructions)
    rewritten = generate_text(settings, prompt).strip()
    if not rewritten:
        raise RuntimeError("The AI returned an empty rewrite.")
    return rewritten
