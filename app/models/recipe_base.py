from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator

from isodate import parse_duration
from isodate.isoerror import ISO8601Error

from .ingredient import Ingredient


class RecipeBase(BaseModel):
	title: str = Field(
		...,
		min_length=1, 
		description="The title or name of the recipe",
		json_schema_extra={"example": "Chocolate Chip Cookies"}
	)

	ingredients: List[Ingredient] = Field(
			...,
			min_length=1,
			description="The list of ingredients required for the recipe",
			json_schema_extra={
					"example": [
							{"ingredient": "Flour", "quantity": "2 cups"},
							{"ingredient": "Sugar", "quantity": "1 cup"},
							{"ingredient": "Chocolate Chips", "quantity": "1 cup"},
					]
			}
	)

	instructions: str = Field(
			...,
			min_length=1,
			description="Step-by-step preparation instructions for the recipe",
			json_schema_extra={"example": "Mix all ingredients together and bake at 350°F for 12 minutes."}
	)

	thumbnail: HttpUrl = Field(
			...,
			description="URL to an image representing the recipe",
			json_schema_extra={"example": "https://example.com/cookies.jpg"}
	)

	cook_time: str = Field(
		...,
		description="The cooking time in ISO 8601 duration format",
		json_schema_extra={"example": "PT12M"}
	)

	prep_time: str = Field(
		..., 
		description="The preparation time in ISO 8601 duration format",
		json_schema_extra={"example": "PT10M"}
	)
	
	serving_size: str = Field(
		...,
		min_length=1, 
		description="The serving size of the recipe",
		json_schema_extra={"example": "12 cookies"}
		)
	
	@field_validator('cook_time', 'prep_time')
	@classmethod
	def validate_iso8601_duration(cls, v):
		"""Validate that cook_time and prep_time are valid ISO 8601 durations."""
		try:
						parse_duration(v)
		except (ISO8601Error, ValueError):
						raise ValueError(f'{v} is not a valid ISO 8601 duration format (e.g., PT10M, PT1H30M)')
		return v

model_config = ConfigDict(frozen=True)