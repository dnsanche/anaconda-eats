from uuid import UUID

from app.models.recipe import Recipe
from pydantic import ConfigDict


class RecipeCreateResponse(Recipe):
    pass

model_config = ConfigDict(frozen=True)
