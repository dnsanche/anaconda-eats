from typing import List, Optional
from pydantic import BaseModel, HttpUrl

from app.models.ingredient import Ingredient


class RecipeUpdateRequest(BaseModel):
    """Payload for partial updates of a recipe."""
    title: Optional[str] = None
    ingredients: Optional[List[Ingredient]] = None
    instructions: Optional[str] = None
    thumbnail: Optional[HttpUrl] = None
    cook_time: Optional[str] = None
    prep_time: Optional[str] = None
    total_time: Optional[str] = None
    serving_size: Optional[str] = None