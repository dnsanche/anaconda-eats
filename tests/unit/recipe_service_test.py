import pytest
from uuid import UUID

from fastapi import HTTPException

from app.models.recipe_create_request import RecipeCreateRequest
from app.models.recipe_update_request import RecipeUpdateRequest
from app.repository.memory import InMemoryRecipeRepository
from app.services.recipe_service import RecipeService




# ------------------------------------------------------------
# Helpers
# ------------------------------------------------------------
def sample_create_payload(title="Test Recipe"):
    return RecipeCreateRequest(
        title=title,
        ingredients=[{"ingredient": "Salt", "quantity": "1 tsp"}],
        instructions="Mix and cook.",
        thumbnail="https://example.com/img.png",
        cook_time="PT5M",
        prep_time="PT2M",
        total_time="PT7M",
        serving_size="Serves 1",
    )


# ------------------------------------------------------------
# TESTS
# ------------------------------------------------------------

def test_create_recipe_success():
    repo = InMemoryRecipeRepository()
    service = RecipeService(repo)

    payload = sample_create_payload("Pancakes")
    recipe = service.create_recipe(payload)

    assert recipe.title == "Pancakes"
    assert isinstance(recipe.id, UUID)

    # Should be stored in repo
    assert len(repo.list()) == 1


def test_create_recipe_duplicate_title_raises_400():
    repo = InMemoryRecipeRepository()
    service = RecipeService(repo)

    service.create_recipe(sample_create_payload("Pancakes"))

    with pytest.raises(HTTPException) as exc:
        service.create_recipe(sample_create_payload("pancakes"))  # lower/upper mix

    assert exc.value.status_code == 400
    assert "already exists" in exc.value.detail


def test_list_or_get_recipe_returns_all_when_no_id():
    repo = InMemoryRecipeRepository()
    service = RecipeService(repo)

    recipe1 = service.create_recipe(sample_create_payload("R1"))
    recipe2 = service.create_recipe(sample_create_payload("R2"))

    result = service.list_or_get_recipe(None)

    assert len(result) == 2
    assert recipe1.id in [r.id for r in result]
    assert recipe2.id in [r.id for r in result]


def test_list_or_get_recipe_valid_id_returns_single():
    repo = InMemoryRecipeRepository()
    service = RecipeService(repo)

    created = service.create_recipe(sample_create_payload("R1"))
    result = service.list_or_get_recipe(created.id)

    assert len(result) == 1
    assert result[0].id == created.id


def test_list_or_get_recipe_invalid_id_raises_404():
    repo = InMemoryRecipeRepository()
    service = RecipeService(repo)

    fake_id = UUID("00000000-0000-0000-0000-000000000000")

    with pytest.raises(HTTPException) as exc:
        service.list_or_get_recipe(fake_id)

    assert exc.value.status_code == 404


def test_update_recipe_success():
    repo = InMemoryRecipeRepository()
    service = RecipeService(repo)

    created = service.create_recipe(sample_create_payload("R1"))

    update_payload = RecipeUpdateRequest(title="Updated Title")
    updated = service.update_recipe(created.id, update_payload)

    assert updated.title == "Updated Title"


def test_update_recipe_invalid_id_raises_404():
    repo = InMemoryRecipeRepository()
    service = RecipeService(repo)

    fake_id = UUID("00000000-0000-0000-0000-000000000000")
    update_payload = RecipeUpdateRequest(title="New Title")

    with pytest.raises(HTTPException) as exc:
        service.update_recipe(fake_id, update_payload)

    assert exc.value.status_code == 404


def test_delete_recipe_success():
    repo = InMemoryRecipeRepository()
    service = RecipeService(repo)

    created = service.create_recipe(sample_create_payload())

    service.delete_recipe(created.id)

    assert len(repo.list()) == 0  # Deleted from repo


def test_delete_recipe_invalid_id_raises_404():
    repo = InMemoryRecipeRepository()
    service = RecipeService(repo)

    fake_id = UUID("00000000-0000-0000-0000-000000000000")

    with pytest.raises(HTTPException) as exc:
        service.delete_recipe(fake_id)

    assert exc.value.status_code == 404
