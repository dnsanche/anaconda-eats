# Anaconda Eats – Recipe API (FastAPI)

This project implements a simple backend API for **Anaconda Eats**, a recipe-sharing app for employees.

The API supports:

- Create a recipe
- Retrieve a list of all recipes (or a single recipe).
- Edit an existing recipe
- Delete an existing recipe

It is implemented using **FastAPI** with Pydantic models and an in-memory repository.

## Running locally

# 1. Create virtual environment
python3 -m venv venv

# 2. Activate it
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the server
uvicorn app.main:app --reload

# 5. Run tests
pytest


