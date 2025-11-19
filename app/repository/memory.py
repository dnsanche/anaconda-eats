from typing import Dict, List, Optional
from uuid import UUID

from app.models.recipe import Recipe
from app.models.recipe_create_request import RecipeCreateRequest
from app.models.recipe_update_request import RecipeUpdateRequest



class InMemoryRecipeRepository:
    """
    Very simple in-memory repository. 
    This class stores recipes in a Python dictionary instead of a real DB.
    In a real system this would be replaced by a database-backed implementation.
    """

    def __init__(self) -> None:
        self._recipes: Dict[UUID, Recipe] = {}

    def list(self) -> List[Recipe]:
        return list(self._recipes.values())

    def get(self, recipe_id: UUID) -> Optional[Recipe]:
        return self._recipes.get(recipe_id)

    def create(self, recipe: Recipe) -> Recipe:
        self._recipes[recipe.id] = recipe
        return recipe

    def update(self, recipe: Recipe) -> Optional[Recipe]:
        # Only allow update if recipe exists
        if recipe.id not in self._recipes:
            return None
        self._recipes[recipe.id] = recipe
        return recipe

    def delete(self, recipe_id: UUID) -> bool:
        return self._recipes.pop(recipe_id, None) is not None


# Singleton repo instance for this simple app
_repo = InMemoryRecipeRepository()


def get_repository() -> InMemoryRecipeRepository:
    """FastAPI dependency hook."""
    return _repo
