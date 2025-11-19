# Anaconda Eats – Recipe API (FastAPI)

This project implements a simple backend API for **Anaconda Eats**, a recipe-sharing app for employees.

The API supports:

- Create a recipe
- Retrieve a list of all recipes (or a single recipe).
- Edit an existing recipe
- Delete an existing recipe

It is implemented using **FastAPI** with Pydantic models and an in-memory repository.

## Running locally

1. `python3 -m venv venv`: Create virtual environment.
2. `source venv/bin/activate`: Activate it.
3. `pip install -r requirements.txt`: Install dependencies.
4. `uvicorn app.main:app --reload`: Run the server.
5. `http://127.0.0.1:8000/docs`: Access the API documentation.

## Testing
This projects has unit and integrations tests.

- `pytest`: Run all tests.
- `pytest tests/unit/`: Run all the unit tests.