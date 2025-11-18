from fastapi.testclient import TestClient
from uuid import UUID

from app.main import app

client = TestClient(app)


def test_create_and_get_recipe():
    payload = {
        "title": "Test Pancakes",
        "ingredients": [
            {"ingredient": "Flour", "quantity": "2 cups"},
            {"ingredient": "Milk", "quantity": "1 cup"},
        ],
        "instructions": "Mix ingredients and cook on a skillet.",
        "thumbnail": "https://example.com/pancakes.png",
        "cook_time": "PT10M",
        "prep_time": "PT5M",
        "total_time": "PT15M",
        "serving_size": "Serves 2",
    }

    # Create
    resp = client.post("/recipes/", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    recipe_id = data["id"]
    assert UUID(recipe_id)  # validate it is a valid UUID string
    assert data["title"] == payload["title"]

    # Fetch single
    resp = client.get(f"/recipes/{recipe_id}")
    assert resp.status_code == 200
    fetched = resp.json()
    assert fetched["title"] == payload["title"]


def test_list_recipes():
    resp = client.get("/recipes/")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_update_recipe():
    # First create
    create_resp = client.post(
        "/recipes/",
        json={
            "title": "Original Title",
            "ingredients": [{"ingredient": "Eggs", "quantity": "3"}],
            "instructions": "Beat eggs.",
            "thumbnail": None,
            "cook_time": None,
            "prep_time": None,
            "total_time": None,
            "serving_size": None,
        },
    )
    recipe_id = create_resp.json()["id"]

    # Update title
    update_resp = client.put(
        f"/recipes/{recipe_id}",
        json={"title": "Updated Title"},
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["title"] == "Updated Title"


def test_delete_recipe():
    create_resp = client.post(
        "/recipes/",
        json={
            "title": "To be deleted",
            "ingredients": [{"ingredient": "Sugar", "quantity": "1 tbsp"}],
            "instructions": "Just delete me.",
            "thumbnail": None,
            "cook_time": None,
            "prep_time": None,
            "total_time": None,
            "serving_size": None,
        },
    )
    recipe_id = create_resp.json()["id"]

    delete_resp = client.delete(f"/recipes/{recipe_id}")
    assert delete_resp.status_code == 204

    get_resp = client.get(f"/recipes/{recipe_id}")
    assert get_resp.status_code == 404
