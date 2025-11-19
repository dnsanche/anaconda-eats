
from typing import List, Optional
from uuid import UUID, uuid4
from fastapi import HTTPException, status
from isodate import parse_duration, duration_isoformat
from app.models.recipe import Recipe
from app.models.recipe_create_request import RecipeCreateRequest
from app.models.recipe_update_request import RecipeUpdateRequest
from app.repository.memory import InMemoryRecipeRepository
from isodate import parse_duration


class RecipeService:
    """Business logic for recipe management."""

    def __init__(self, repo: InMemoryRecipeRepository):
        self.repo = repo
    
    @staticmethod
    def _calculate_total_time(cook_time: str, prep_time: str) -> str:    
        try:
            cook_duration = parse_duration(cook_time)
            prep_duration = parse_duration(prep_time)
            total = cook_duration + prep_duration
            return duration_isoformat(total)  # returns ISO 8601 format like 'PT15M'
        except Exception:
            return None  # fallback if parsing fails

    def create_recipe(self, payload: RecipeCreateRequest) -> Recipe:
        # Prevent duplicate titles
        for recipe in self.repo.list():
            if recipe.title.lower() == payload.title.lower():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="A recipe with this title already exists.",
                )
        # Calculate total_time from cook_time + prep_time
        calculated_total = self._calculate_total_time(payload.cook_time, payload.prep_time)  
        
        # Convert payload to dict, add id and total_time, then create Recipe
        recipe_data = payload.model_dump()
        recipe_data["id"] = uuid4()
        recipe_data["total_time"] = calculated_total
        
        recipe = Recipe(**recipe_data)
        
        return self.repo.create(recipe)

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
        # 1. Load existing (needed to merge)
        existing = self.repo.get(recipe_id)
        if not existing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Recipe with id={recipe_id} not found",
            )

        # 2. Prepare merge only with provided fields
        update_data = update.model_dump(exclude_unset=True, exclude_none=True)
        # if either cook_time or prep_time is being changed, compute the total_time
        if "cook_time" in update_data or "prep_time" in update_data:
            cook = update_data.get("cook_time", existing.cook_time)
            prep = update_data.get("prep_time", existing.prep_time)
            calculated_total = self._calculate_total_time(cook, prep)
            update_data["total_time"] = calculated_total

        # 3) Build new Recipe (preserve id)
        data = existing.model_dump()
        data.update(update_data)
        data["id"] = existing.id
        updated_recipe = Recipe(**data)

        result = self.repo.update(updated_recipe)
        if not result:
            # repo reported not found (race condition)
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Recipe with id={recipe_id} not found",
            )
        return result

    def delete_recipe(self, recipe_id: UUID) -> None:
        deleted = self.repo.delete(recipe_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Recipe with id={recipe_id} not found",
            )
