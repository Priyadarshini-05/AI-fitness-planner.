from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Dict, Any, Optional
import json
import logging
from datetime import datetime
import uuid

from app.models.user_models import UserProfile, WorkoutPlan, DietPlan, ChatMessage
from app.services.fitness_planner import FitnessPlanner
from app.services.vector_db import VectorDBService
from app.services.gemini_service import GeminiService

router = APIRouter()
fitness_planner = FitnessPlanner()
vector_db = VectorDBService()
gemini_service = GeminiService()

# Initialize logger
logger = logging.getLogger(__name__)

# In-memory storage (replace with database in production)
user_profiles = {}
workout_plans = {}
diet_plans = {}
conversations = {}
user_progress = {}


@router.post("/user/profile", response_model=Dict[str, Any])
async def create_user_profile(profile_data: Dict[str, Any]):
    """Create a new user profile"""
    try:
        user_profile = fitness_planner.create_user_profile(profile_data)
        user_id = str(uuid.uuid4())

        # Store profile
        user_profiles[user_id] = user_profile.dict()

        # Calculate TDEE and BMR
        try:
            tdee = fitness_planner.calculate_tdee(user_profile)
            bmr = fitness_planner.calculate_bmr(user_profile)
            recommended_calories = _calculate_recommended_calories(user_profile, tdee)

            calculations = {
                "bmr": round(bmr, 2),
                "tdee": round(tdee, 2),
                "recommended_calories": recommended_calories
            }
        except Exception as calc_error:
            logger.warning(f"Calculation error, using defaults: {str(calc_error)}")
            calculations = {
                "bmr": 0,
                "tdee": 0,
                "recommended_calories": 2000
            }

        logger.info(f"Created profile for user {user_id}: {user_profile.fitness_goal}")

        return {
            "message": "Profile created successfully",
            "user_id": user_id,
            "profile": user_profile.dict(),
            "calculations": calculations
        }
    except Exception as e:
        logger.error(f"Error creating profile: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/user/profile/{user_id}")
async def get_user_profile(user_id: str):
    """Get user profile by ID"""
    if user_id not in user_profiles:
        raise HTTPException(status_code=404, detail="User profile not found")

    return {
        "user_id": user_id,
        "profile": user_profiles[user_id]
    }


@router.put("/user/profile/{user_id}")
async def update_user_profile(user_id: str, profile_data: Dict[str, Any]):
    """Update user profile"""
    try:
        if user_id not in user_profiles:
            raise HTTPException(status_code=404, detail="User profile not found")

        user_profile = fitness_planner.create_user_profile(profile_data)
        user_profiles[user_id] = user_profile.dict()

        return {
            "message": "Profile updated successfully",
            "profile": user_profiles[user_id]
        }
    except Exception as e:
        logger.error(f"Error updating profile: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/workout/generate", response_model=Dict[str, Any])
async def generate_workout_plan(profile_data: Dict[str, Any], user_id: Optional[str] = None):
    """Generate personalized workout plan"""
    try:
        user_profile = fitness_planner.create_user_profile(profile_data)

        # If user_id provided, store the profile
        if user_id and user_id in user_profiles:
            user_profiles[user_id] = user_profile.dict()

        workout_plan = fitness_planner.generate_workout_plan(user_profile)
        plan_data = workout_plan.dict()

        # Store plan if user_id provided
        if user_id:
            workout_plans[user_id] = plan_data
            plan_data["user_id"] = user_id

        logger.info(f"Generated workout plan for fitness goal: {user_profile.fitness_goal}")

        return {
            "message": "Workout plan generated successfully",
            "plan": plan_data
        }
    except Exception as e:
        logger.error(f"Error generating workout plan: {str(e)}")
        # Return a basic fallback plan
        return {
            "message": "Generated basic workout plan (AI service temporarily unavailable)",
            "plan": _get_fallback_workout_plan(profile_data)
        }


@router.get("/workout/plan/{user_id}")
async def get_workout_plan(user_id: str):
    """Get workout plan by user ID"""
    if user_id not in workout_plans:
        raise HTTPException(status_code=404, detail="Workout plan not found")

    return {
        "user_id": user_id,
        "plan": workout_plans[user_id]
    }


@router.post("/diet/generate", response_model=Dict[str, Any])
async def generate_diet_plan(profile_data: Dict[str, Any], user_id: Optional[str] = None):
    """Generate personalized diet plan"""
    try:
        user_profile = fitness_planner.create_user_profile(profile_data)

        # If user_id provided, store the profile
        if user_id and user_id in user_profiles:
            user_profiles[user_id] = user_profile.dict()

        diet_plan = fitness_planner.generate_diet_plan(user_profile)
        plan_data = diet_plan.dict()

        # Store plan if user_id provided
        if user_id:
            diet_plans[user_id] = plan_data
            plan_data["user_id"] = user_id

        logger.info(f"Generated diet plan for dietary preference: {user_profile.dietary_preference}")

        return {
            "message": "Diet plan generated successfully",
            "plan": plan_data
        }
    except Exception as e:
        logger.error(f"Error generating diet plan: {str(e)}")
        # Return a basic fallback plan
        return {
            "message": "Generated basic diet plan (AI service temporarily unavailable)",
            "plan": _get_fallback_diet_plan(profile_data)
        }


@router.get("/diet/plan/{user_id}")
async def get_diet_plan(user_id: str):
    """Get diet plan by user ID"""
    if user_id not in diet_plans:
        raise HTTPException(status_code=404, detail="Diet plan not found")

    return {
        "user_id": user_id,
        "plan": diet_plans[user_id]
    }


@router.post("/chat/{user_id}")
async def chat_with_ai(user_id: str, message_data: Dict[str, Any]):
    """Chat with AI fitness coach"""
    try:
        if not message_data.get('message', '').strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty")

        message = message_data['message']

        if user_id not in conversations:
            conversations[user_id] = []

        # Get AI response
        response = fitness_planner.get_fitness_chat_response(
            message,
            conversations[user_id]
        )

        # Store conversation
        timestamp = datetime.now().isoformat()
        conversations[user_id].extend([
            {"message": message, "is_user": True, "timestamp": timestamp},
            {"message": response, "is_user": False, "timestamp": timestamp}
        ])

        # Keep only last 20 messages
        if len(conversations[user_id]) > 20:
            conversations[user_id] = conversations[user_id][-20:]

        return {
            "response": response,
            "user_id": user_id,
            "timestamp": timestamp
        }
    except Exception as e:
        logger.error(f"Error in chat: {str(e)}")
        return {
            "response": "I'm having trouble connecting right now. Please try again later.",
            "user_id": user_id,
            "timestamp": datetime.now().isoformat()
        }


@router.get("/chat/{user_id}/history")
async def get_chat_history(user_id: str, limit: int = 10):
    """Get chat history for user"""
    if user_id not in conversations:
        return {
            "user_id": user_id,
            "conversation": []
        }

    conversation = conversations[user_id][-limit:] if limit > 0 else conversations[user_id]

    return {
        "user_id": user_id,
        "conversation": conversation
    }

@router.get("/chat/{user_id}/history")
async def get_chat_history(user_id: str, limit: int = 10):
    """Get chat history for user"""
    if user_id not in conversations:
        return {
            "user_id": user_id,
            "conversation": []
        }

    conversation = conversations[user_id][-limit:] if limit > 0 else conversations[user_id]

    return {
        "user_id": user_id,
        "conversation": conversation
    }


@router.delete("/chat/{user_id}/history")
async def clear_chat_history(user_id: str):
    """Clear chat history for user"""
    if user_id in conversations:
        conversations[user_id] = []

    return {
        "message": "Chat history cleared successfully",
        "user_id": user_id
    }


@router.post("/progress/track")
async def track_progress(request_data: Dict[str, Any]):
    """Track user progress"""
    try:
        # Extract data from request body
        profile_data = request_data.get("profile_data")
        current_weight = request_data.get("current_weight")
        measurements = request_data.get("measurements", {})
        user_id = request_data.get("user_id")
        notes = request_data.get("notes", "")

        if not profile_data:
            raise HTTPException(status_code=400, detail="profile_data is required")
        if current_weight is None:
            raise HTTPException(status_code=400, detail="current_weight is required")

        user_profile = fitness_planner.create_user_profile(profile_data)

        progress_data = {
            "initial_weight": user_profile.weight,
            "current_weight": current_weight,
            "weight_change": current_weight - user_profile.weight,
            "measurements": measurements,
            "timestamp": datetime.now().isoformat(),
            "notes": notes,
            "recommendations": _generate_basic_recommendations(user_profile, current_weight)
        }

        # Store progress if user_id provided
        if user_id:
            if user_id not in user_progress:
                user_progress[user_id] = []
            user_progress[user_id].append(progress_data)

        return {
            "message": "Progress tracked successfully",
            "progress": progress_data,
            "user_id": user_id
        }
    except Exception as e:
        logger.error(f"Error tracking progress: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/progress/{user_id}")
async def get_progress_history(user_id: str, limit: int = 5):
    """Get progress history for user"""
    if user_id not in user_progress:
        return {
            "user_id": user_id,
            "progress_history": []
        }

    progress_history = user_progress[user_id][-limit:] if limit > 0 else user_progress[user_id]

    return {
        "user_id": user_id,
        "progress_history": progress_history
    }


@router.get("/exercises/search")
async def search_exercises(
        query: str = "fitness",
        muscle_group: Optional[str] = None,
        equipment: Optional[str] = None,
        difficulty: Optional[str] = None,
        limit: int = 10
):
    """Search exercises from database"""
    try:
        filters = {}
        if muscle_group:
            filters["muscle_group"] = muscle_group
        if equipment:
            filters["equipment"] = equipment
        if difficulty:
            filters["difficulty"] = difficulty

        exercises = fitness_planner.search_exercises(query, filters, limit)

        return {
            "query": query,
            "filters": filters,
            "results_count": len(exercises),
            "results": exercises
        }
    except Exception as e:
        logger.error(f"Error searching exercises: {str(e)}")
        return {
            "query": query,
            "filters": {},
            "results_count": 0,
            "results": []
        }

@router.get("/exercises/muscle-groups")
async def get_muscle_groups():
    """Get available muscle groups"""
    muscle_groups = [
        "chest", "back", "legs", "shoulders", "arms",
        "core", "glutes", "full_body", "cardio"
    ]
    return {
        "muscle_groups": muscle_groups
    }


@router.get("/exercises/equipment")
async def get_equipment_list():
    """Get available equipment types"""
    equipment_types = [
        "bodyweight", "dumbbells", "barbell", "kettlebell",
        "resistance_bands", "stability_ball", "pull_up_bar",
        "bench", "yoga_mat"
    ]
    return {
        "equipment": equipment_types
    }


@router.get("/fitness/tips")
async def get_fitness_tips(category: Optional[str] = None, limit: int = 5):
    """Get fitness tips and advice"""
    try:
        tips = vector_db.get_fitness_advice(
            query=category if category else "general fitness tips",
            n_results=limit
        )

        return {
            "category": category,
            "tips_count": len(tips),
            "tips": tips
        }
    except Exception as e:
        logger.error(f"Error getting fitness tips: {str(e)}")
        return {
            "category": category,
            "tips_count": 0,
            "tips": []
        }


@router.get("/health/check")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "api": "running",
            "database": "connected"
        }
    }


# Helper methods
def _calculate_recommended_calories(user_profile: UserProfile, tdee: float) -> float:
    """Calculate recommended calorie targets based on fitness goal"""
    adjustments = {
        "weight_loss": -500,
        "muscle_gain": 300,
        "maintenance": 0,
        "endurance": 200,
        "flexibility": 0
    }

    adjustment = adjustments.get(user_profile.fitness_goal.value, 0)
    return round(tdee + adjustment, 2)


def _get_fallback_workout_plan(profile_data: Dict) -> Dict:
    """Fallback workout plan when AI service is unavailable"""
    return {
        "plan_id": "fallback_plan",
        "user_profile": profile_data,
        "weekly_schedule": {
            "day1": {
                "focus": "Full Body Strength",
                "exercises": [
                    {"name": "Push-ups", "sets": "3", "reps": "10-15", "rest": "60s"},
                    {"name": "Bodyweight Squats", "sets": "3", "reps": "15-20", "rest": "60s"},
                    {"name": "Plank", "sets": "3", "reps": "30-60s", "rest": "30s"}
                ]
            },
            "day2": {
                "focus": "Rest or Active Recovery",
                "exercises": [
                    {"name": "Walking", "sets": "1", "reps": "30min", "rest": "0s"}
                ]
            },
            "day3": {
                "focus": "Upper Body & Core",
                "exercises": [
                    {"name": "Push-ups", "sets": "3", "reps": "10-15", "rest": "60s"},
                    {"name": "Plank", "sets": "3", "reps": "30-60s", "rest": "30s"},
                    {"name": "Glute Bridges", "sets": "3", "reps": "15-20", "rest": "60s"}
                ]
            }
        },
        "duration": profile_data.get('workout_duration', 45),
        "intensity": "moderate"
    }


def _get_fallback_diet_plan(profile_data: Dict) -> Dict:
    """Fallback diet plan when AI service is unavailable"""
    return {
        "plan_id": "fallback_diet",
        "user_profile": profile_data,
        "daily_calories": 2000,
        "macronutrients": {
            "protein_grams": 150,
            "carbs_grams": 200,
            "fat_grams": 67
        },
        "meal_plan": {
            "breakfast": [
                {"food": "Oatmeal with fruits", "portion": "1 bowl", "calories": 350}
            ],
            "lunch": [
                {"food": "Grilled chicken salad", "portion": "Large bowl", "calories": 450}
            ],
            "dinner": [
                {"food": "Fish with vegetables", "portion": "1 plate", "calories": 500}
            ],
            "snacks": [
                {"food": "Greek yogurt", "portion": "1 cup", "calories": 150}
            ]
        },
        "restrictions": profile_data.get('allergies', []) + profile_data.get('health_conditions', [])
    }


def _generate_basic_recommendations(user_profile: UserProfile, current_weight: float) -> List[str]:
    """Generate basic recommendations based on progress"""
    weight_change = current_weight - user_profile.weight
    recommendations = []

    if user_profile.fitness_goal.value == "weight_loss":
        if weight_change > 1:
            recommendations.append("Consider increasing cardio exercise frequency and monitoring calorie intake")
        elif weight_change < -1:
            recommendations.append("Great progress! Maintain your current routine and focus on consistency")
        else:
            recommendations.append("Stay consistent with your workout and diet plan")

    elif user_profile.fitness_goal.value == "muscle_gain":
        if weight_change < 0.5:
            recommendations.append("Consider increasing protein intake and training intensity")
        elif weight_change > 1:
            recommendations.append("Excellent progress! Ensure you're getting enough protein for muscle recovery")
        else:
            recommendations.append("Focus on progressive overload in your workouts")

    elif user_profile.fitness_goal.value == "maintenance":
        if abs(weight_change) > 1:
            recommendations.append("Adjust calorie intake to maintain current weight")
        else:
            recommendations.append("Good job maintaining your weight! Keep up the balanced routine")

    return recommendations if recommendations else ["Keep up the good work! Stay consistent with your fitness journey."]