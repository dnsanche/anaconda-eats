from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends

from app.models.recipe import Recipe
from app.models.recipe_create_request import RecipeCreateRequest
from app.models.recipe_create_response import RecipeCreateResponse
from app.models.recipe_update_request import RecipeUpdateRequest
from app.models.recipe_update_response import RecipeUpdateResponse
from app.repository.memory import get_repository
from app.services.recipe_service import RecipeService


router = APIRouter(
    prefix="/recipes", 
    tags=["recipes"]
)

def get_recipe_service(repo=Depends(get_repository)):
    return RecipeService(repo)

@router.post(
        "", 
        response_model= RecipeCreateResponse, 
        status_code=201,
        responses={
        400: {"description": "A recipe with this title already exists."},
    }
)
def create_recipe(
    payload: RecipeCreateRequest, 
    service: RecipeService = Depends(get_recipe_service),
):
    return service.create_recipe(payload)

@router.get("/", response_model=List[Recipe])
def list_or_get_recipe(
    recipe_id: Optional[UUID] = None, 
    service: RecipeService = Depends(get_recipe_service),
):
    return service.list_or_get_recipe(recipe_id)

@router.put("/{recipe_id}", response_model=RecipeUpdateResponse)
def update_recipe(
    recipe_id: UUID, 
    payload: RecipeUpdateRequest, 
    service: RecipeService = Depends(get_recipe_service),
):
    return service.update_recipe(recipe_id, payload)


@router.delete("/{recipe_id}", status_code=204)
def delete_recipe(
    recipe_id: UUID, 
    service: RecipeService = Depends(get_recipe_service)):
    return service.delete_recipe(recipe_id)

