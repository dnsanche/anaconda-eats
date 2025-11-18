from typing import Dict, List, Optional
from uuid import UUID, uuid4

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

    def create(self, recipe_in: RecipeCreateRequest) -> Recipe:
        recipe = Recipe(id=uuid4(), **recipe_in.model_dump())
        self._recipes[recipe.id] = recipe
        return recipe

    def update(self, recipe_id: UUID, recipe_in: RecipeUpdateRequest) -> Optional[Recipe]:
        existing = self._recipes.get(recipe_id)
        if not existing:
            return None

        data = existing.model_dump()
        update_data = recipe_in.model_dump(exclude_unset=True)

        data.update(update_data)
        updated = Recipe(**data)
        self._recipes[recipe_id] = updated
        return updated

    def delete(self, recipe_id: UUID) -> bool:
        return self._recipes.pop(recipe_id, None) is not None


# Singleton repo instance for this simple app
_repo = InMemoryRecipeRepository()


def get_repository() -> InMemoryRecipeRepository:
    """FastAPI dependency hook."""
    return _repo
