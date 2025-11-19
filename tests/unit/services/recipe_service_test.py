import pytest
from uuid import UUID

from fastapi import HTTPException

from app.models.recipe_create_request import RecipeCreateRequest
from app.models.recipe_update_request import RecipeUpdateRequest
from app.repository.memory import InMemoryRecipeRepository
from app.services.recipe_service import RecipeService


# Fixtures
# ------------------------------------------------------------
@pytest.fixture
def repo():
    return InMemoryRecipeRepository()


@pytest.fixture
def service(repo):
    return RecipeService(repo)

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

def test_create_recipe_success(service,repo):
    payload = sample_create_payload("Pancakes")
    recipe = service.create_recipe(payload)

    assert recipe.title == "Pancakes"
    assert isinstance(recipe.id, UUID)

    # Should be stored in repo
    assert len(repo.list()) == 1


def test_create_recipe_duplicate_title_raises_400(service):
    service.create_recipe(sample_create_payload("Pancakes"))

    with pytest.raises(HTTPException) as exc:
        service.create_recipe(sample_create_payload("pancakes"))  # lower/upper mix

    assert exc.value.status_code == 400
    assert "already exists" in exc.value.detail


def test_list_or_get_recipe_returns_all_when_no_id(service):
    recipe1 = service.create_recipe(sample_create_payload("R1"))
    recipe2 = service.create_recipe(sample_create_payload("R2"))

    result = service.list_or_get_recipe(None)

    assert len(result) == 2
    assert recipe1.id in [r.id for r in result]
    assert recipe2.id in [r.id for r in result]


def test_list_or_get_recipe_valid_id_returns_single(service):
    created = service.create_recipe(sample_create_payload("R1"))
    result = service.list_or_get_recipe(created.id)

    assert len(result) == 1
    assert result[0].id == created.id


def test_list_or_get_recipe_invalid_id_raises_404(service):
    fake_id = UUID("00000000-0000-0000-0000-000000000000")

    with pytest.raises(HTTPException) as exc:
        service.list_or_get_recipe(fake_id)

    assert exc.value.status_code == 404


def test_update_recipe_title_only(service):
    """Test updating only the title field (partial update)."""
    created = service.create_recipe(sample_create_payload("Original Title"))
    original_instructions = created.instructions

    update_payload = RecipeUpdateRequest(title="New Title")
    updated = service.update_recipe(created.id, update_payload)

    assert updated.title == "New Title"
    assert updated.instructions == original_instructions
    assert updated.id == created.id


def test_update_recipe_multiple_fields(service):
    """Test updating multiple fields at once."""
    created = service.create_recipe(sample_create_payload("Original"))

    update_payload = RecipeUpdateRequest(
        title="Updated Title",
        serving_size="Serves 4"
    )
    updated = service.update_recipe(created.id, update_payload)

    assert updated.title == "Updated Title"
    assert updated.serving_size == "Serves 4"
    assert updated.instructions == created.instructions  # unchanged


def test_update_recipe_cook_time_recalculates_total_time(service):
    """Test that updating cook_time recalculates total_time."""
    created = service.create_recipe(sample_create_payload("Recipe"))
    # Original: cook_time=PT5M, prep_time=PT2M, total_time should be PT7M

    update_payload = RecipeUpdateRequest(cook_time="PT10M")
    updated = service.update_recipe(created.id, update_payload)

    assert updated.cook_time == "PT10M"
    assert updated.prep_time == "PT2M"  # unchanged
    # total_time should be recalculated: 10M + 2M = 12M
    assert updated.total_time == "PT12M"


def test_update_recipe_prep_time_recalculates_total_time(service):
    """Test that updating prep_time recalculates total_time."""
    created = service.create_recipe(sample_create_payload("Recipe"))

    update_payload = RecipeUpdateRequest(prep_time="PT15M")
    updated = service.update_recipe(created.id, update_payload)

    assert updated.prep_time == "PT15M"
    assert updated.cook_time == "PT5M"  # unchanged
    # total_time should be recalculated: 5M + 15M = 20M
    assert updated.total_time == "PT20M"


def test_update_recipe_both_cook_and_prep_time_recalculates_total_time(service):
    """Test that updating both cook and prep times recalculates total_time."""
    created = service.create_recipe(sample_create_payload("Recipe"))

    update_payload = RecipeUpdateRequest(cook_time="PT20M", prep_time="PT10M")
    updated = service.update_recipe(created.id, update_payload)

    assert updated.cook_time == "PT20M"
    assert updated.prep_time == "PT10M"
    # total_time should be recalculated: 20M + 10M = 30M
    assert updated.total_time == "PT30M"


def test_update_recipe_does_not_recalculate_if_times_unchanged(service):
    """Test that total_time is NOT recalculated when cook/prep times are unchanged."""
    created = service.create_recipe(sample_create_payload("Recipe"))
    original_total = created.total_time

    update_payload = RecipeUpdateRequest(title="New Title")
    updated = service.update_recipe(created.id, update_payload)

    assert updated.total_time == original_total

def test_update_recipe_invalid_id_raises_404(service):
    """Test that updating a non-existent recipe raises 404."""
    fake_id = UUID("00000000-0000-0000-0000-000000000000")
    update_payload = RecipeUpdateRequest(title="New Title")

    with pytest.raises(HTTPException) as exc:
        service.update_recipe(fake_id, update_payload)

    assert exc.value.status_code == 404


def test_update_recipe_preserves_id(service):
    """Test that update preserves the original recipe ID."""
    created = service.create_recipe(sample_create_payload("Original"))
    original_id = created.id

    update_payload = RecipeUpdateRequest(title="Updated")
    updated = service.update_recipe(original_id, update_payload)

    assert updated.id == original_id


def test_update_recipe_omitted_fields_do_not_change(service):
    """Test that omitted fields in update request remain unchanged."""
    created = service.create_recipe(sample_create_payload("Original"))
    original_ingredients = created.ingredients
    original_instructions = created.instructions

    update_payload = RecipeUpdateRequest(title="New Title")
    updated = service.update_recipe(created.id, update_payload)

    assert updated.ingredients == original_ingredients
    assert updated.instructions == original_instructions
    assert updated.title == "New Title"


def test_delete_recipe_success(service, repo):
    created = service.create_recipe(sample_create_payload())

    service.delete_recipe(created.id)

    assert len(repo.list()) == 0  # Deleted from repo


def test_delete_recipe_invalid_id_raises_404(service):
    fake_id = UUID("00000000-0000-0000-0000-000000000000")

    with pytest.raises(HTTPException) as exc:
        service.delete_recipe(fake_id)

    assert exc.value.status_code == 404
