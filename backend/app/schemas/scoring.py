from pydantic import BaseModel, Field


class EmailScore(BaseModel):
    score: int = Field(ge=0, le=100)
    label: str
    issues: list[str]
    word_count: int = Field(ge=0)
