from pydantic import BaseModel, Field, ConfigDict

class Ingredient(BaseModel):
    """Model representing an ingredient and its quantity."""
    ingredient: str = Field(..., example="Flour")
    quantity: str = Field(..., example="2 cups")

    # Optional, but safe: makes Ingredient immutable
    model_config = ConfigDict(frozen=True)
