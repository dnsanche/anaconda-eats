from uuid import UUID

from app.models.recipe_base import RecipeBase

class Recipe(RecipeBase):
    id: UUID
