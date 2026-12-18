from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class BatchOptions(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tone: str = Field(default="Professional", min_length=2, max_length=50)
    goal: str = Field(default="Start a conversation", min_length=2, max_length=100)
    provider: Literal["openai", "mistral", "groq", "gemini"] = "groq"
    sender_context: str = Field(default="", max_length=10_000)


class BatchRowResult(BaseModel):
    row_number: int = Field(ge=2)
    status: str
    prospect_name: str | None = None
    email_id: str | None = None
    error_code: str | None = None


class BatchResponse(BaseModel):
    batch_id: str
    total_rows: int
    succeeded: int
    failed: int
    results: list[BatchRowResult]
