from pydantic import BaseModel, ConfigDict, Field


class CampaignCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=200)
    goal: str = Field(min_length=2, max_length=100)
    tone: str = Field(default="Professional", min_length=2, max_length=50)
    sender_context: str = Field(default="", max_length=10_000)
