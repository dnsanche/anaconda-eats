from typing import List, Optional
from pydantic import BaseModel, HttpUrl, ConfigDict, Field, field_validator
from isodate import parse_duration
from app.models.ingredient import Ingredient


class RecipeUpdateRequest(BaseModel):
    """Payload for partial updates of a recipe."""
    title: Optional[str] = Field(None, min_length=1)
    ingredients: Optional[List[Ingredient]] = Field(None, min_length=1)
    instructions: Optional[str] = Field(None, min_length=1)
    thumbnail: Optional[HttpUrl] = Field(None, description="URL to an image representing the recipe")
    cook_time: Optional[str] = Field(None, min_length=1, description="The cooking time in ISO 8601 duration format", json_schema_extra={"example": "PT10M"})
    prep_time: Optional[str] = Field(None, min_length=1, description="The preparation time in ISO 8601 duration format", json_schema_extra={"example": "PT10M"})
    serving_size: Optional[str] = Field(None, min_length=1)

    @field_validator("cook_time", "prep_time")
    @classmethod
    def validate_iso8601_duration(cls, v):
        if v is None:
            return v
        try:
            parse_duration(v)
        except Exception:
            raise ValueError(f"{v} is not a valid ISO 8601 duration (e.g., PT10M)")
        return v
model_config = ConfigDict(frozen=True)