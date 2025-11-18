from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, Field

from .ingredient import Ingredient


class RecipeBase(BaseModel):
	"""Model representing a recipe with ingredients and metadata.

	Fields:
	- title: recipe title
	- ingredients: list of Ingredient models
	- instructions: preparation instructions (string)
	- thumbnail: file URL for an image (string)
	- cook_time, prep_time, total_time: ISO 8601 duration strings (e.g. "PT20M")
	- serving_size: textual serving size
	"""

	title: str = Field(..., example="Flour")
	
	ingredients: List[Ingredient] = Field(
        ...,
        example=[
            {"ingredient": "Flour", "quantity": "2 cups"},
            {"ingredient": "Sugar", "quantity": "1 cup"},
            {"ingredient": "Chocolate Chips", "quantity": "1 cup"},
        ]
    )
	
	instructions: str = Field(
        ...,
        example="Mix all ingredients together and bake at 350°F for 12 minutes."
    )
	
	thumbnail: str = Field(
        ...,
        example="https://example.com/cookies.jpg"
    )
	
	cook_time: str = Field(..., example="PT12M")
	
	prep_time: str = Field(..., example="PT10M")
	
	total_time: str = Field(..., example="PT22M")
	
	serving_size: str = Field(..., example="12 cookies")

	# Optional, but safe: makes Recipe immutable
	model_config = ConfigDict(frozen=True)