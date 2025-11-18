from fastapi import FastAPI

from app.routers import recipes


app = FastAPI(
    title="Anaconda Eats API",
    description="Simple recipe-sharing backend for Anaconda employees.",
    version="0.1.0",
)

# Register routers
app.include_router(recipes.router, prefix="/recipes", tags=["recipes"])
