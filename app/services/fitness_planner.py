from typing import Dict, Any, List
from app.models.user_models import UserProfile, WorkoutPlan, DietPlan
from app.services.vector_db import VectorDBService
import uuid
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Try to import Gemini service, fallback to mock
try:
    from app.services.gemini_service import GeminiService

    GEMINI_AVAILABLE = True
    logger.info("✅ Gemini service imported successfully")
except Exception as e:
    logger.warning(f"⚠️ Gemini service not available: {e}")
    try:
        from app.services.mock_gemini_service import MockGeminiService as GeminiService

        GEMINI_AVAILABLE = False
        logger.info("✅ Using mock Gemini service")
    except Exception as e2:
        logger.error(f"❌ Could not import any Gemini service: {e2}")


        # Create a basic fallback
        class FallbackService:
            def chat_about_fitness(self, message, history=None):
                return "Service temporarily unavailable. Please try the workout and diet planning features."

            def generate_workout_plan(self, profile, exercises=None):
                return {"weekly_schedule": {}, "error": "Service unavailable"}

            def generate_diet_plan(self, profile):
                return {"meal_plan": {}, "error": "Service unavailable"}


        GeminiService = FallbackService
        GEMINI_AVAILABLE = False


class FitnessPlanner:
    def __init__(self):
        try:
            self.gemini_service = GeminiService()
            if not GEMINI_AVAILABLE:
                logger.info("🎯 Using mock service - provides realistic fitness responses")
            else:
                logger.info("🎯 Using real Gemini API service")
        except Exception as e:
            logger.error(f"❌ Failed to initialize AI service: {e}")
            # Final fallback
            self.gemini_service = None

        self.vector_db = VectorDBService()

    def create_user_profile(self, profile_data: Dict[str, Any]) -> UserProfile:
        """Create and validate user profile"""
        return UserProfile(**profile_data)

    def calculate_bmr(self, user_profile: UserProfile) -> float:
        """Calculate Basal Metabolic Rate using Mifflin-St Jeor Equation"""
        try:
            if user_profile.gender.lower() == "male":
                bmr = (10 * user_profile.weight) + (6.25 * user_profile.height) - (5 * user_profile.age) + 5
            else:
                bmr = (10 * user_profile.weight) + (6.25 * user_profile.height) - (5 * user_profile.age) - 161
            return max(bmr, 1200)  # Minimum safe BMR
        except Exception as e:
            logger.error(f"BMR calculation error: {str(e)}")
            return 1500  # Fallback BMR

    def calculate_tdee(self, user_profile: UserProfile) -> float:
        """Calculate Total Daily Energy Expenditure"""
        try:
            bmr = self.calculate_bmr(user_profile)

            activity_multipliers = {
                "sedentary": 1.2,
                "lightly_active": 1.375,
                "moderately_active": 1.55,
                "very_active": 1.725,
                "extremely_active": 1.9
            }

            multiplier = activity_multipliers.get(user_profile.activity_level.value, 1.2)
            tdee = bmr * multiplier

            return max(tdee, bmr)  # Ensure TDEE is at least BMR
        except Exception as e:
            logger.error(f"TDEE calculation error: {str(e)}")
            return 2000  # Fallback TDEE

    def generate_workout_plan(self, user_profile: UserProfile) -> WorkoutPlan:
        """Generate personalized workout plan"""
        try:
            if self.gemini_service is None:
                return self._get_basic_workout_plan(user_profile)

            # Search for suitable exercises
            filters = {
                "equipment": {"$in": user_profile.available_equipment + ["bodyweight"]}
            }

            available_exercises = self.vector_db.search_exercises(
                query=user_profile.fitness_goal.value,
                filters=filters,
                n_results=20
            )

            # Generate plan using AI service
            user_profile_dict = user_profile.dict()
            ai_plan = self.gemini_service.generate_workout_plan(
                user_profile_dict,
                available_exercises
            )

            return WorkoutPlan(
                plan_id=str(uuid.uuid4()),
                user_profile=user_profile,
                weekly_schedule=ai_plan.get("weekly_schedule", {}),
                exercises=available_exercises,
                duration=user_profile.workout_duration,
                intensity=ai_plan.get("intensity", "moderate")
            )
        except Exception as e:
            logger.error(f"Workout plan generation error: {str(e)}")
            return self._get_basic_workout_plan(user_profile)

    def generate_diet_plan(self, user_profile: UserProfile) -> DietPlan:
        """Generate personalized diet plan"""
        try:
            if self.gemini_service is None:
                return self._get_basic_diet_plan(user_profile)

            tdee = self.calculate_tdee(user_profile)

            # Generate plan using AI service
            user_profile_dict = user_profile.dict()
            user_profile_dict["calculated_tdee"] = tdee

            ai_plan = self.gemini_service.generate_diet_plan(user_profile_dict)

            return DietPlan(
                plan_id=str(uuid.uuid4()),
                user_profile=user_profile,
                daily_calories=ai_plan.get("daily_calories", 2000),
                macronutrients=ai_plan.get("macronutrients", {}),
                meal_plan=ai_plan.get("meal_plan", {}),
                restrictions=user_profile.allergies + user_profile.health_conditions
            )
        except Exception as e:
            logger.error(f"Diet plan generation error: {str(e)}")
            return self._get_basic_diet_plan(user_profile)

    def get_fitness_chat_response(self, message: str, history: List[Dict] = None) -> str:
        """Get response for fitness-related chat"""
        try:
            if self.gemini_service is None:
                return "I'm currently unavailable. Please check your AI service configuration."
            return self.gemini_service.chat_about_fitness(message, history)
        except Exception as e:
            logger.error(f"Chat error: {str(e)}")
            return "I'm having trouble responding right now. Please try again later."

    def _get_basic_workout_plan(self, user_profile: UserProfile) -> WorkoutPlan:
        """Basic fallback workout plan"""
        goal = user_profile.fitness_goal.value
        days = user_profile.workout_days

        # Create basic schedule based on days
        weekly_schedule = {}
        for day in range(1, days + 1):
            if day % 2 == 1:  # Odd days - strength focus
                weekly_schedule[f"day{day}"] = {
                    "focus": "Strength Training",
                    "exercises": [
                        {"name": "Push-ups", "sets": "3", "reps": "10-15", "rest": "60s"},
                        {"name": "Bodyweight Squats", "sets": "3", "reps": "15-20", "rest": "60s"},
                        {"name": "Plank", "sets": "3", "reps": "30-60s", "rest": "30s"}
                    ]
                }
            else:  # Even days - cardio/active recovery
                weekly_schedule[f"day{day}"] = {
                    "focus": "Cardio & Mobility",
                    "exercises": [
                        {"name": "Jumping Jacks", "sets": "3", "reps": "30-45", "rest": "30s"},
                        {"name": "Lunges", "sets": "3", "reps": "10-12 each", "rest": "45s"},
                        {"name": "Dynamic Stretching", "sets": "1", "reps": "5-10 mins", "rest": "0s"}
                    ]
                }

        return WorkoutPlan(
            plan_id=str(uuid.uuid4()),
            user_profile=user_profile,
            weekly_schedule=weekly_schedule,
            exercises=[],
            duration=user_profile.workout_duration,
            intensity="moderate"
        )

    def _get_basic_diet_plan(self, user_profile: UserProfile) -> DietPlan:
        """Basic fallback diet plan"""
        goal = user_profile.fitness_goal.value
        dietary_pref = user_profile.dietary_preference.value

        # Adjust calories based on goal
        base_calories = 2000
        if goal == "weight_loss":
            base_calories = 1800
        elif goal == "muscle_gain":
            base_calories = 2500

        # Adjust protein based on goal
        protein = 150
        if goal == "muscle_gain":
            protein = 180
        elif goal == "weight_loss":
            protein = 140

        # Base meal plan
        meal_plan = {
            "breakfast": [{"food": "Oatmeal with fruits", "portion": "1 bowl", "calories": 350}],
            "lunch": [{"food": "Grilled protein with vegetables", "portion": "1 plate", "calories": 500}],
            "dinner": [{"food": "Baked fish with sweet potato", "portion": "1 plate", "calories": 550}],
            "snacks": [
                {"food": "Greek yogurt", "portion": "1 cup", "calories": 150},
                {"food": "Mixed nuts", "portion": "Small handful", "calories": 200}
            ]
        }

        # Adjust for dietary preferences
        if dietary_pref == "vegetarian":
            meal_plan["lunch"][0]["food"] = "Lentil curry with rice"
            meal_plan["dinner"][0]["food"] = "Tofu stir-fry with vegetables"
        elif dietary_pref == "vegan":
            meal_plan["breakfast"][0]["food"] = "Smoothie with plant protein"
            meal_plan["lunch"][0]["food"] = "Chickpea salad"
            meal_plan["dinner"][0]["food"] = "Vegetable curry with quinoa"
            meal_plan["snacks"][0]["food"] = "Hummus with vegetables"

        return DietPlan(
            plan_id=str(uuid.uuid4()),
            user_profile=user_profile,
            daily_calories=base_calories,
            macronutrients={
                "protein_grams": protein,
                "carbs_grams": 200,
                "fat_grams": 70
            },
            meal_plan=meal_plan,
            restrictions=user_profile.allergies + user_profile.health_conditions
        )

    def track_progress(self, user_profile: UserProfile, current_weight: float, measurements: Dict[str, float]) -> Dict[
        str, Any]:
        """Track user progress and provide insights"""
        try:
            initial_weight = user_profile.weight
            weight_change = current_weight - initial_weight

            progress_data = {
                "initial_weight": initial_weight,
                "current_weight": current_weight,
                "weight_change": weight_change,
                "measurements": measurements,
                "timestamp": datetime.now().isoformat(),
                "recommendations": self._generate_progress_recommendations(user_profile, weight_change)
            }

            return progress_data
        except Exception as e:
            logger.error(f"Progress tracking error: {str(e)}")
            return {
                "error": "Could not track progress",
                "timestamp": datetime.now().isoformat()
            }

    def _generate_progress_recommendations(self, user_profile: UserProfile, weight_change: float) -> List[str]:
        """Generate recommendations based on progress"""
        recommendations = []
        goal = user_profile.fitness_goal.value

        if goal == "weight_loss":
            if weight_change > 1:  # Gained weight
                recommendations.append(
                    "Consider increasing cardio exercise frequency and monitoring calorie intake more closely.")
            elif weight_change < -2:  # Lost significant weight
                recommendations.append("Great progress! Ensure you're eating enough protein to maintain muscle mass.")
            elif -2 <= weight_change <= -0.5:  # Good progress
                recommendations.append("Excellent! Continue with your current routine.")
            else:  # Slow progress
                recommendations.append("Stay consistent. Consider tracking food intake more accurately.")

        elif goal == "muscle_gain":
            if weight_change < 0.5:  # Not gaining
                recommendations.append(
                    "Consider increasing calorie intake by 200-300 calories and ensuring adequate protein.")
            elif weight_change > 1:  # Good progress
                recommendations.append("Great gains! Ensure your strength is increasing along with weight.")
            else:  # Moderate progress
                recommendations.append("Good progress. Focus on progressive overload in your workouts.")

        elif goal == "maintenance":
            if abs(weight_change) > 1:
                recommendations.append("Adjust calorie intake slightly to maintain your current weight.")
            else:
                recommendations.append("Perfect maintenance! Keep up the balanced routine.")

        # Add general recommendations
        if not recommendations:
            recommendations.append("Stay consistent with your workout and nutrition plan.")

        recommendations.append("Remember to stay hydrated and get adequate sleep for recovery.")

        return recommendations

    def search_exercises(self, query: str, filters: Dict[str, Any] = None, limit: int = 10) -> List[Dict]:
        """Search exercises from database"""
        try:
            return self.vector_db.search_exercises(query, filters, limit)
        except Exception as e:
            logger.error(f"Exercise search error: {str(e)}")
            return []

    def get_fitness_tips(self, category: str = None, limit: int = 5) -> List[str]:
        """Get fitness tips and advice"""
        try:
            query = category if category else "general fitness tips"
            return self.vector_db.get_fitness_advice(query, limit)
        except Exception as e:
            logger.error(f"Fitness tips error: {str(e)}")
            return []