from pydantic import BaseModel, ConfigDict, Field
from uuid import UUID


class GeneratedEmail(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str | None = None
    subject: str = Field(min_length=1, max_length=500)
    email_body: str = Field(min_length=1, max_length=20_000)
    follow_up: str = Field(min_length=1, max_length=10_000)
    personalisation_points: list[str] = Field(default_factory=list)
    assumptions_or_missing_information: list[str] = Field(default_factory=list)
    provider_metadata: dict[str, str]
    save_warning: str | None = None


class DraftSave(BaseModel):
    model_config = ConfigDict(extra="forbid")
    subject: str = Field(min_length=1, max_length=500)
    email_body: str = Field(min_length=1, max_length=20_000)
    follow_up: str = Field(min_length=1, max_length=10_000)
    provider: str = Field(pattern=r"^(openai|mistral|groq|gemini)$")
    model: str = Field(min_length=1, max_length=200)
    personalisation_points: list[str] = Field(default_factory=list, max_length=100)
    assumptions_or_missing_information: list[str] = Field(default_factory=list, max_length=100)
    id: UUID
    campaign_id: UUID | None = None


class EmailUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    subject: str | None = Field(default=None, min_length=1, max_length=500)
    email_body: str | None = Field(default=None, min_length=1, max_length=20_000)
    follow_up: str | None = Field(default=None, min_length=1, max_length=10_000)


class RewriteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    instruction: str = Field(default="Make it clearer and more natural.", max_length=1_000)
    tone: str = Field(default="Professional", min_length=2, max_length=50)
    provider: str = Field(default="groq", pattern=r"^(openai|mistral|groq|gemini)$")
