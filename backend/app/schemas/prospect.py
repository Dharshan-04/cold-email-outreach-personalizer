from pydantic import BaseModel, ConfigDict, Field


class ProspectCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=200)
    email: str | None = Field(default=None, max_length=320)
    job_title: str | None = Field(default=None, max_length=200)
    company: str | None = Field(default=None, max_length=200)
    industry: str | None = Field(default=None, max_length=120)
    profile_text: str | None = Field(default=None, max_length=20_000)
    source_url: str | None = Field(default=None, max_length=2_000)


class Prospect(ProspectCreate):
    id: str
    user_id: str
    created_at: str
