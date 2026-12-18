"""Streamlit application for personalised cold outreach."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from config.settings import get_settings
from modules.ai_generator import (
    AIConfigurationError,
    AIProviderError,
    generate_email,
)
from modules.csv_processor import process_prospect_rows, read_prospect_csv
from modules.email_rewriter import rewrite_email
from modules.email_scorer import evaluate_email
from modules.profile_parser import parse_profile
from modules.prompt_builder import build_generation_prompt
from utils.exporter import results_to_csv
from utils.validators import validate_csv_upload, validate_profile_text


st.set_page_config(
    page_title="Cold Outreach Personaliser",
    page_icon="✉️",
    layout="wide",
)

style_path = Path(__file__).parent / "assets" / "style.css"
if style_path.exists():
    st.markdown(f"<style>{style_path.read_text()}</style>", unsafe_allow_html=True)

st.title("Cold Outreach Personaliser")
st.caption("Create tailored, natural outreach for individual prospects or CSV lists.")

settings = get_settings()


def render_error(error: Exception) -> None:
    """Display a clear user-facing error."""

    if isinstance(error, AIConfigurationError):
        st.error(str(error))
    elif isinstance(error, AIProviderError):
        st.error(str(error))
    elif isinstance(error, ValueError):
        st.error(str(error))
    else:
        st.error(f"Unexpected error: {error}")


individual_tab, bulk_tab, rewrite_tab, score_tab = st.tabs(
    ["Individual", "CSV Bulk", "Rewrite", "Quality Check"]
)

with individual_tab:
    col_profile, col_options = st.columns([2, 1])
    with col_profile:
        profile_text = st.text_area(
            "Prospect profile",
            height=220,
            placeholder=(
                "Name, role, company, industry, recent activity, and a relevant "
                "observation..."
            ),
        )
    with col_options:
        tone = st.selectbox(
            "Communication tone",
            ["Professional", "Friendly", "Conversational", "Confident", "Warm"],
        )
        goal = st.selectbox(
            "Outreach goal",
            [
                "Book a discovery call",
                "Request a product demo",
                "Start a conversation",
                "Explore a partnership",
                "Invite to an event",
            ],
        )

    if st.button("Generate outreach", type="primary"):
        try:
            clean_profile = validate_profile_text(profile_text)
            profile = parse_profile(clean_profile)
            prompt = build_generation_prompt(profile, tone, goal)
            result = generate_email(settings, prompt)

            st.session_state["last_subject"] = result["subject"]
            st.session_state["last_email"] = result["email_body"]
            st.subheader(result["subject"])
            st.markdown("**Email**")
            st.write(result["email_body"])
            st.markdown("**Follow-up**")
            st.write(result["follow_up"])
        except Exception as error:
            render_error(error)

with bulk_tab:
    bulk_tone = st.selectbox(
        "Bulk communication tone",
        ["Professional", "Friendly", "Conversational", "Confident", "Warm"],
        key="bulk_tone",
    )
    bulk_goal = st.selectbox(
        "Bulk outreach goal",
        [
            "Book a discovery call",
            "Request a product demo",
            "Start a conversation",
            "Explore a partnership",
            "Invite to an event",
        ],
        key="bulk_goal",
    )
    uploaded = st.file_uploader("Upload prospect CSV", type=["csv"])

    if uploaded and st.button("Process CSV", type="primary", key="process_csv"):
        content = uploaded.getvalue()
        try:
            validate_csv_upload(uploaded.name, content)
            frame = read_prospect_csv(content)

            def process_row(raw: dict[str, object]) -> dict[str, object]:
                profile = parse_profile(raw)
                prompt = build_generation_prompt(profile, bulk_tone, bulk_goal)
                generated = generate_email(settings, prompt)
                return {
                    "name": profile.name,
                    "company": profile.company,
                    "role": profile.role,
                    "subject": generated["subject"],
                    "email_body": generated["email_body"],
                    "follow_up": generated["follow_up"],
                }

            successes, failures = process_prospect_rows(frame, process_row)
            st.session_state["bulk_results"] = successes
            st.success(f"Generated {len(successes)} of {len(frame)} emails.")
            if successes:
                st.dataframe(successes, use_container_width=True)
            if failures:
                st.warning(f"{len(failures)} records failed.")
                st.dataframe(failures, use_container_width=True)
        except Exception as error:
            render_error(error)

    if st.session_state.get("bulk_results"):
        try:
            csv_bytes = results_to_csv(st.session_state["bulk_results"])
            st.download_button(
                "Download generated emails",
                data=csv_bytes,
                file_name="generated_outreach.csv",
                mime="text/csv",
            )
        except Exception as error:
            render_error(error)

with rewrite_tab:
    rewrite_text = st.text_area("Email to rewrite", height=220)
    rewrite_tone = st.selectbox(
        "Rewrite tone",
        ["More professional", "More friendly", "More concise", "More confident"],
        key="rewrite_tone",
    )
    rewrite_instructions = st.text_input(
        "Optional instructions",
        placeholder="Example: remove jargon and make the CTA softer",
    )

    if st.button("Rewrite email", type="primary"):
        try:
            rewritten = rewrite_email(
                settings,
                rewrite_text,
                rewrite_tone,
                rewrite_instructions,
            )
            st.text_area("Rewritten email", rewritten, height=220)
        except Exception as error:
            render_error(error)

with score_tab:
    score_subject = st.text_input("Subject line")
    score_body = st.text_area("Email body", height=220)
    if st.button("Evaluate email"):
        evaluation = evaluate_email(score_subject, score_body)
        st.metric(
            "Quality score",
            f"{evaluation['score']}/100",
            evaluation["label"],
        )
        st.write(f"{evaluation['word_count']} words")
        if evaluation["issues"]:
            st.subheader("Suggestions")
            for issue in evaluation["issues"]:
                st.write(f"- {issue}")
        else:
            st.success("No major issues detected.")
