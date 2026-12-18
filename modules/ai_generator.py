"""AI provider integration for structured cold outreach generation."""

from __future__ import annotations

import json
from typing import Any

from config.settings import Settings


class AIConfigurationError(RuntimeError):
    """Raised when no usable API provider is configured."""


class AIProviderError(RuntimeError):
    """Raised when a provider request fails."""


def _extract_json(text: str) -> dict[str, Any]:
    """Extract and validate the supported JSON response shape."""

    candidate = text.strip()
    if candidate.startswith("```"):
        lines = candidate.splitlines()
        candidate = "\n".join(
            line for line in lines
            if not line.strip().startswith("```")
        ).strip()

    try:
        parsed = json.loads(candidate)
    except json.JSONDecodeError:
        start = candidate.find("{")
        end = candidate.rfind("}")
        if start < 0 or end <= start:
            raise AIProviderError("The AI returned malformed JSON.")
        try:
            parsed = json.loads(candidate[start:end + 1])
        except json.JSONDecodeError as exc:
            raise AIProviderError("The AI returned malformed JSON.") from exc

    if not isinstance(parsed, dict):
        raise AIProviderError("The AI JSON response must be an object.")

    missing = {"subject", "email_body", "follow_up"} - parsed.keys()
    if missing:
        raise AIProviderError(
            f"The AI response is missing: {', '.join(sorted(missing))}"
        )

    result: dict[str, Any] = {}
    for key in ("subject", "email_body", "follow_up"):
        value = parsed[key]
        if not isinstance(value, str) or not value.strip():
            raise AIProviderError("The AI returned an invalid email field.")
        result[key] = value.strip()
    for key in ("personalisation_points", "assumptions_or_missing_information"):
        value = parsed.get(key, [])
        if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
            raise AIProviderError("The AI returned invalid evidence.")
        result[key] = [v.strip() for v in value if v.strip()]
    return result


def _provider_order(settings: Settings) -> list[str]:
    provider = settings.ai_provider
    known = {"openai", "mistral", "groq", "gemini"}
    if provider in known:
        return [provider]
    raise AIConfigurationError(
        "AI_PROVIDER must be one of: openai, mistral, groq, gemini."
    )


def generate_with_openai(settings: Settings, prompt: str) -> str:
    """Call OpenAI."""

    if not settings.openai_api_key:
        raise AIConfigurationError("OPENAI_API_KEY is not configured.")
    try:
        from openai import OpenAI

        client = OpenAI(api_key=settings.openai_api_key)
        response = client.chat.completions.create(
            model=settings.openai_model,
            temperature=0.7,
            messages=[
                {"role": "system", "content": "You are an expert B2B outreach writer."},
                {"role": "user", "content": prompt},
            ],
        )
        content = response.choices[0].message.content
        if not content:
            raise AIProviderError("OpenAI returned an empty response.")
        return content
    except AIConfigurationError:
        raise
    except Exception as exc:
        raise AIProviderError(f"OpenAI request failed: {exc}") from exc


def generate_with_mistral(settings: Settings, prompt: str) -> str:
    """Call Mistral."""

    if not settings.mistral_api_key:
        raise AIConfigurationError("MISTRAL_API_KEY is not configured.")
    try:
        from mistralai import Mistral

        client = Mistral(api_key=settings.mistral_api_key)
        response = client.chat.complete(
            model=settings.mistral_model,
            temperature=0.7,
            messages=[
                {"role": "system", "content": "You are an expert B2B outreach writer."},
                {"role": "user", "content": prompt},
            ],
        )
        content = response.choices[0].message.content
        if not content:
            raise AIProviderError("Mistral returned an empty response.")
        return content
    except AIConfigurationError:
        raise
    except Exception as exc:
        raise AIProviderError(f"Mistral request failed: {exc}") from exc


def generate_with_groq(settings: Settings, prompt: str) -> str:
    """Call Groq."""

    if not settings.groq_api_key:
        raise AIConfigurationError("GROQ_API_KEY is not configured.")
    try:
        from groq import Groq

        client = Groq(api_key=settings.groq_api_key)
        response = client.chat.completions.create(
            model=settings.groq_model,
            temperature=0.7,
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert B2B outreach writer.",
                },
                {"role": "user", "content": prompt},
            ],
        )
        content = response.choices[0].message.content
        if not content:
            raise AIProviderError("Groq returned an empty response.")
        return content
    except AIConfigurationError:
        raise
    except Exception as exc:
        raise AIProviderError(f"Groq request failed: {exc}") from exc


def generate_with_gemini(settings: Settings, prompt: str) -> str:
    """Call Google Gemini."""

    if not settings.gemini_api_key:
        raise AIConfigurationError("GEMINI_API_KEY is not configured.")
    try:
        from google import genai
        from google.genai.types import GenerateContentConfig

        client = genai.Client(api_key=settings.gemini_api_key)
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
            config=GenerateContentConfig(
                system_instruction="You are an expert B2B outreach writer.",
                temperature=0.7,
            ),
        )
        if not response.text:
            raise AIProviderError("Gemini returned an empty response.")
        return response.text
    except AIConfigurationError:
        raise
    except Exception as exc:
        raise AIProviderError(f"Gemini request failed: {exc}") from exc


def generate_text(settings: Settings, prompt: str) -> str:
    """Generate text using the configured provider."""

    provider = _provider_order(settings)[0]
    if provider == "openai":
        return generate_with_openai(settings, prompt)
    if provider == "mistral":
        return generate_with_mistral(settings, prompt)
    if provider == "groq":
        return generate_with_groq(settings, prompt)
    return generate_with_gemini(settings, prompt)


def generate_email(settings: Settings, prompt: str) -> dict[str, str]:
    """Generate and parse a structured email response."""

    text = generate_text(settings, prompt)
    return _extract_json(text)
