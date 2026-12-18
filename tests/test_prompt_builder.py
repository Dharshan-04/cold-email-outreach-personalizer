"""Tests for prompt construction."""
"""Tests for prompt construction."""

from modules.profile_parser import ProspectProfile
from modules.prompt_builder import build_generation_prompt


def test_generation_prompt_contains_profile_and_request():
    profile = ProspectProfile(
        name="Jordan Lee",
        company="Northstar Analytics",
        role="VP of Revenue",
    )

    prompt = build_generation_prompt(profile, "Friendly", "Book a discovery call")

    assert "Jordan Lee" in prompt
    assert "Friendly" in prompt
    assert "Book a discovery call" in prompt
    assert "Return valid JSON" in prompt
