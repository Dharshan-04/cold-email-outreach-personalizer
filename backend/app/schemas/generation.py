from pydantic import BaseModel, ConfigDict, Field
from uuid import UUID


class GenerationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    profile_text: str = Field(min_length=10, max_length=20_000)
    tone: str = Field(default="Professional", min_length=2, max_length=50)
    goal: str = Field(default="Start a conversation", min_length=2, max_length=100)
    provider: str = Field(default="groq", pattern=r"^(openai|mistral|groq|gemini)$")
    sender_context: str = Field(default="", max_length=10_000)
    use_brand_voice: bool = False
    fallback_provider: str | None = Field(default=None, pattern=r"^(openai|mistral|groq|gemini)$")
    campaign_id: UUID | None = None
