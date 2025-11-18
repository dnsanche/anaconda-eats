
from typing import List, Optional
from uuid import UUID
from fastapi import HTTPException, status
from app.models.recipe import Recipe
from app.models.recipe_create_request import RecipeCreateRequest
from app.models.recipe_update_request import RecipeUpdateRequest
from app.repository.memory import InMemoryRecipeRepository


class RecipeService:
    """Business logic for recipe management."""

    def __init__(self, repo: InMemoryRecipeRepository):
        self.repo = repo

    def create_recipe(self, payload: RecipeCreateRequest) -> Recipe:
        # Example business rule: Prevent duplicate titles
        for recipe in self.repo.list():
            if recipe.title.lower() == payload.title.lower():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="A recipe with this title already exists.",
                )
        
        return self.repo.create(payload)

    def list_or_get_recipe(self, recipe_id: Optional[UUID]) -> List[Recipe]:
        """
        If recipe_id is provided → return a list containing that recipe (or raise 404)
        If recipe_id is not provided → return all recipes
        """

        # If the client passes an ID, fetch a single item
        if recipe_id:
            recipe = self.repo.get(recipe_id)
            if not recipe:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Recipe {recipe_id} not found",
                )
            return [recipe]

        # Else return ALL recipes
        return self.repo.list()

    def update_recipe(self, recipe_id: UUID, update: RecipeUpdateRequest) -> Recipe:
        updated = self.repo.update(recipe_id, update)
        if not updated:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Recipe with id={recipe_id} not found",
            )
        return updated

    def delete_recipe(self, recipe_id: UUID) -> None:
        deleted = self.repo.delete(recipe_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Recipe with id={recipe_id} not found",
            )
