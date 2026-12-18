from pydantic import BaseModel, ConfigDict, Field


class BrandSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    company_name: str = Field(default="", max_length=200)
    product_description: str = Field(default="", max_length=10_000)
    target_audience: str = Field(default="", max_length=2_000)
    brand_voice: str = Field(default="", max_length=2_000)
    avoided_terms: list[str] = Field(default_factory=list, max_length=50)
