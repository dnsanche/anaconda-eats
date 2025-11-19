from pydantic import BaseModel, Field, ConfigDict

class Ingredient(BaseModel):
    ingredient: str = Field(
        ...,
        min_length=1, 
        description = "Name of the ingredient",
        json_schema_extra={"example": "Flour"})
    
    quantity: str = Field(
        ...,
        min_length=1,
        description = "Quantity of the ingredient", 
        json_schema_extra={"example": "2 cups"})

    model_config = ConfigDict(frozen=True)
