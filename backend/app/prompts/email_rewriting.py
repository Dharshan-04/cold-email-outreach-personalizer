from modules.prompt_builder import build_rewrite_prompt


def build_prompt(email_text: str, tone: str, instruction: str) -> str:
    return build_rewrite_prompt(email_text, tone, instruction)
