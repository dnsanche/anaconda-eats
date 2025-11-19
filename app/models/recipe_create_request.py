from .recipe_base import RecipeBase
from pydantic import ConfigDict

class RecipeCreateRequest(RecipeBase):
    pass

model_config = ConfigDict(frozen=True)