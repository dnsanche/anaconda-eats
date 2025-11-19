
from uuid import UUID

from app.models.recipe import Recipe
from pydantic import ConfigDict



class RecipeUpdateResponse(Recipe):
    pass

model_config = ConfigDict(frozen=True)
