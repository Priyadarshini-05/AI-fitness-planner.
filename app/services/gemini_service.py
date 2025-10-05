import google.generativeai as genai
import os
from dotenv import load_dotenv
from typing import List, Dict, Any
import json
import logging

load_dotenv()

logger = logging.getLogger(__name__)


class GeminiService:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.model = None
        self.initialize_gemini()

    def initialize_gemini(self):
        """Initialize Gemini with simple approach"""
        try:
            if not self.api_key or self.api_key == "YOUR_GEMINI_API_KEY":
                logger.warning("❌ No valid Gemini API key found")
                return

            # Configure Gemini
            genai.configure(api_key=self.api_key)

            # Get available models
            models = genai.list_models()
            text_models = []

            for model in models:
                if 'generateContent' in model.supported_generation_methods:
                    text_models.append(model.name)

            if not text_models:
                logger.warning("❌ No text generation models found")
                return

            # Use the first available text model
            model_name = text_models[0]
            logger.info(f"🔄 Using model: {model_name}")

            self.model = genai.GenerativeModel(model_name)

            # Test the connection
            test_response = self.model.generate_content("Say 'Ready' in one word.")
            if test_response.text:
                logger.info(f"✅ Gemini API initialized successfully with model: {model_name}")
            else:
                logger.warning("❌ Model test failed")
                self.model = None

        except Exception as e:
            logger.error(f"❌ Gemini initialization failed: {str(e)}")
            self.model = None

    def chat_about_fitness(self, message: str, conversation_history: List[Dict] = None) -> str:
        """Chat with AI about fitness - USE GEMINI API"""
        # Always try Gemini first if available
        if self.model is not None:
            try:
                logger.info(f"📤 Using Gemini API for: {message}")

                # Simple prompt for better reliability
                prompt = f"""You are an expert fitness coach. Answer this fitness question helpfully and practically:

User Question: {message}

Provide specific, actionable advice. Keep it under 250 words. Be encouraging and focus on practical tips they can use today."""

                # Generate response
                response = self.model.generate_content(
                    prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.8,  # More creative
                        top_p=0.9,
                        top_k=40,
                        max_output_tokens=500,
                    )
                )

                if response and response.text:
                    logger.info("✅ Gemini response received")
                    return response.text
                else:
                    logger.warning("❌ Gemini returned empty response")

            except Exception as e:
                logger.error(f"❌ Gemini API error: {str(e)}")

        # Fallback to dynamic mock responses
        logger.info("🔄 Using dynamic mock response as fallback")
        return self._get_dynamic_mock_response(message)

    def _get_dynamic_mock_response(self, message: str) -> str:
        """Dynamic mock responses that vary based on input"""
        import random
        import time

        message_lower = message.lower()

        # Add randomness based on time and message content
        random_seed = hash(message + str(time.time())) % 100
        response_type = random_seed % 3

        if any(word in message_lower for word in ['weight loss', 'lose weight', 'fat loss']):
            responses = [
                """For effective weight loss, focus on creating a sustainable calorie deficit of 300-500 calories daily. Combine strength training 3x/week with cardio 2-3x/week. Prioritize protein intake and stay hydrated. Remember, consistency beats perfection!""",

                """Weight loss success comes from small, consistent habits. Try intermittent fasting, increase daily steps, and focus on whole foods. Strength training is crucial to maintain muscle while losing fat.""",

                """Start with these weight loss basics: track your food intake, drink water before meals, get 7-8 hours of sleep, and find activities you enjoy. Progress takes time - be patient with yourself!"""
            ]
            return responses[response_type]

        elif any(word in message_lower for word in ['muscle', 'gain', 'build', 'strength']):
            responses = [
                """To build muscle, focus on progressive overload in your workouts. Aim for 1.6-2.2g of protein per kg of body weight daily. Get adequate sleep and allow 48 hours recovery between working the same muscle groups.""",

                """Muscle growth requires consistent training and proper nutrition. Compound exercises like squats, push-ups, and rows are most effective. Eat in a slight calorie surplus and prioritize protein timing around workouts.""",

                """For muscle building: train each muscle group 2-3x weekly, focus on proper form, consume enough calories, and be patient. Results take time but are worth the effort!"""
            ]
            return responses[response_type]

        elif any(word in message_lower for word in ['beginner', 'start', 'new']):
            responses = [
                """Welcome to fitness! Start with 2-3 full body workouts weekly. Focus on learning proper form with basic exercises like squats, push-ups, and planks. Consistency is more important than intensity.""",

                """Great decision to start your fitness journey! Begin with bodyweight exercises, focus on form, and gradually increase intensity. Remember to rest and recover - that's when progress happens.""",

                """As a beginner, focus on building habits rather than perfection. Start with 30-minute workouts 3x/week, include both strength and cardio, and listen to your body. You've got this!"""
            ]
            return responses[response_type]

        elif any(word in message_lower for word in ['protein', 'diet', 'nutrition']):
            responses = [
                """Protein is essential for muscle repair and satiety. Active individuals need 1.2-1.6g per kg of body weight daily. Good sources include chicken, fish, eggs, Greek yogurt, and legumes.""",

                """For optimal nutrition, balance your plate with protein, complex carbs, and healthy fats. Stay hydrated and include plenty of vegetables. Meal timing matters less than total daily intake.""",

                """Nutrition basics: eat protein with every meal, include colorful vegetables, choose whole foods over processed, and listen to your hunger cues. Stay consistent for best results!"""
            ]
            return responses[response_type]

        else:
            generic_responses = [
                """I'd love to help you with your fitness goals! Could you tell me more about what you'd like to achieve? Whether it's weight loss, muscle gain, improved endurance, or general health, I'm here to help!""",

                """Great question! I can assist with workout plans, nutrition advice, exercise techniques, or motivation strategies. What specific area would you like to focus on today?""",

                """I'm excited to help you on your fitness journey! To give you the best advice, could you share more about your goals and current routine? Let's work together to create a plan that works for you!"""
            ]
            return generic_responses[response_type]

    def generate_workout_plan(self, user_profile: Dict[str, Any], available_exercises: List[Dict] = None) -> Dict[
        str, Any]:
        """Generate workout plan - try Gemini first"""
        if self.model is not None:
            try:
                prompt = f"""Create a {user_profile.get('workout_days', 3)}-day workout plan for:
Goal: {user_profile.get('fitness_goal', 'fitness')}
Equipment: {user_profile.get('available_equipment', ['bodyweight'])}
Duration: {user_profile.get('workout_duration', 45)} minutes per session

Provide specific exercises with sets and reps for each day. Return as simple JSON."""

                response = self.model.generate_content(prompt)
                if response.text:
                    try:
                        return json.loads(response.text)
                    except:
                        pass
            except Exception as e:
                logger.error(f"Gemini workout error: {e}")

        # Fallback to mock plan
        return self._get_mock_workout_plan(user_profile)

    def generate_diet_plan(self, user_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Generate diet plan - try Gemini first"""
        if self.model is not None:
            try:
                prompt = f"""Create a daily meal plan for:
Goal: {user_profile.get('fitness_goal', 'maintenance')}
Diet: {user_profile.get('dietary_preference', 'balanced')}
Calories: {user_profile.get('calculated_tdee', 2000)}

Provide breakfast, lunch, dinner, and snacks with portions. Return as simple JSON."""

                response = self.model.generate_content(prompt)
                if response.text:
                    try:
                        return json.loads(response.text)
                    except:
                        pass
            except Exception as e:
                logger.error(f"Gemini diet error: {e}")

        # Fallback to mock plan
        return self._get_mock_diet_plan(user_profile)

    def _get_mock_workout_plan(self, user_profile: Dict) -> Dict:
        """Fallback mock workout plan"""
        goal = user_profile.get('fitness_goal', 'maintenance')
        days = user_profile.get('workout_days', 3)

        if goal == 'weight_loss':
            exercises = [
                {"name": "Jumping Jacks", "sets": "3", "reps": "30-45", "rest": "30s"},
                {"name": "Bodyweight Squats", "sets": "3", "reps": "15-20", "rest": "45s"},
                {"name": "Push-ups", "sets": "3", "reps": "10-15", "rest": "45s"}
            ]
            focus = "Fat Burning"
        elif goal == 'muscle_gain':
            exercises = [
                {"name": "Push-ups", "sets": "4", "reps": "8-12", "rest": "60s"},
                {"name": "Bodyweight Squats", "sets": "4", "reps": "12-15", "rest": "60s"},
                {"name": "Plank", "sets": "3", "reps": "45-60s", "rest": "30s"}
            ]
            focus = "Strength"
        else:
            exercises = [
                {"name": "Push-ups", "sets": "3", "reps": "10-15", "rest": "60s"},
                {"name": "Bodyweight Squats", "sets": "3", "reps": "15-20", "rest": "60s"},
                {"name": "Plank", "sets": "3", "reps": "30-45s", "rest": "30s"}
            ]
            focus = "Full Body"

        schedule = {}
        for day in range(1, days + 1):
            schedule[f"day{day}"] = {
                "focus": focus,
                "exercises": exercises
            }

        return {
            "weekly_schedule": schedule,
            "duration": user_profile.get('workout_duration', 45),
            "intensity": "moderate"
        }

    def _get_mock_diet_plan(self, user_profile: Dict) -> Dict:
        """Fallback mock diet plan"""
        goal = user_profile.get('fitness_goal', 'maintenance')

        calories = {
            'weight_loss': 1800,
            'muscle_gain': 2500,
            'maintenance': 2200
        }.get(goal, 2000)

        protein = {
            'weight_loss': 140,
            'muscle_gain': 180,
            'maintenance': 150
        }.get(goal, 150)

        return {
            "daily_calories": calories,
            "macronutrients": {
                "protein_grams": protein,
                "carbs_grams": 200,
                "fat_grams": 70
            },
            "meal_plan": {
                "breakfast": [{"food": "Oatmeal with fruits", "portion": "1 bowl", "calories": 350}],
                "lunch": [{"food": "Grilled protein with vegetables", "portion": "1 plate", "calories": 500}],
                "dinner": [{"food": "Baked fish with sweet potato", "portion": "1 plate", "calories": 550}],
                "snacks": [{"food": "Greek yogurt", "portion": "1 cup", "calories": 150}]
            }
        }
