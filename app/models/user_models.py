from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class FitnessGoal(str, Enum):
    WEIGHT_LOSS = "weight_loss"
    MUSCLE_GAIN = "muscle_gain"
    MAINTENANCE = "maintenance"
    ENDURANCE = "endurance"
    FLEXIBILITY = "flexibility"

class ActivityLevel(str, Enum):
    SEDENTARY = "sedentary"
    LIGHTLY_ACTIVE = "lightly_active"
    MODERATELY_ACTIVE = "moderately_active"
    VERY_ACTIVE = "very_active"
    EXTREMELY_ACTIVE = "extremely_active"

class DietaryPreference(str, Enum):
    VEGETARIAN = "vegetarian"
    VEGAN = "vegan"
    OMNIVORE = "omnivore"
    KETO = "keto"
    PALEO = "paleo"
    GLUTEN_FREE = "gluten_free"

class UserProfile(BaseModel):
    age: int = Field(..., ge=15, le=100)
    gender: str = Field(..., pattern="^(male|female|other)$")
    height: float = Field(..., ge=100, le=250)  # in cm
    weight: float = Field(..., ge=30, le=300)   # in kg
    fitness_goal: FitnessGoal
    activity_level: ActivityLevel
    dietary_preference: DietaryPreference
    health_conditions: List[str] = []
    allergies: List[str] = []
    available_equipment: List[str] = []
    workout_days: int = Field(..., ge=1, le=7)
    workout_duration: int = Field(..., ge=15, le=180)  # in minutes

class WorkoutPlan(BaseModel):
    plan_id: str
    user_profile: UserProfile
    weekly_schedule: Dict[str, Any]
    exercises: List[Dict[str, Any]]
    duration: int
    intensity: str

class DietPlan(BaseModel):
    plan_id: str
    user_profile: UserProfile
    daily_calories: int
    macronutrients: Dict[str, float]
    meal_plan: Dict[str, List[Dict[str, Any]]]
    restrictions: List[str]

class ChatMessage(BaseModel):
    message: str
    is_user: bool
    timestamp: str