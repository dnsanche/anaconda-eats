from pydantic import Field, field_validator, ConfigDict
from isodate import parse_duration
from isodate.isoerror import ISO8601Error

from uuid import UUID

from app.models.recipe_base import RecipeBase

class Recipe(RecipeBase):
	id: UUID

	total_time: str = Field(
		..., 
		description="The total time in ISO 8601 duration format",
		json_schema_extra={"example": "PT22M"}
	)

	model_config = ConfigDict(frozen=True)

	
	@field_validator('total_time')
	@classmethod
	def validate_iso8601_duration(cls, v):
		"""Validate that total_time is valid ISO 8601 durations."""
		try:
						parse_duration(v)
		except (ISO8601Error, ValueError):
						raise ValueError(f'{v} is not a valid ISO 8601 duration format (e.g., PT10M, PT1H30M)')
		return v
