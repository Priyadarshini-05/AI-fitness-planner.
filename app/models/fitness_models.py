from pydantic import BaseModel
from typing import List, Optional

class Exercise(BaseModel):
    id: str
    name: str
    description: str
    muscle_group: str
    equipment: str
    difficulty: str
    instructions: List[str]
    calories_burned: float  # per minute
    image_url: Optional[str] = None

class FoodItem(BaseModel):
    id: str
    name: str
    calories: float
    protein: float
    carbs: float
    fat: float
    category: str
    allergens: List[str]