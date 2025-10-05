import random
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


class MockGeminiService:
    """Mock service that provides fitness responses without API issues"""

    def __init__(self):
        logger.info("✅ Using Mock Gemini Service - No API issues!")

    def chat_about_fitness(self, message: str, conversation_history: List[Dict] = None) -> str:
        """Provide intelligent mock fitness responses"""
        message_lower = message.lower()

        # Enhanced response database
        responses = {
            'weight loss': """**Weight Loss Strategy:**
• Create a 300-500 calorie deficit daily
• Combine cardio (30-45 mins, 4-5x/week) with strength training (2-3x/week)
• Focus on protein-rich foods to maintain muscle
• Include plenty of vegetables and fiber for fullness
• Stay consistent and be patient - aim for 0.5-1kg loss per week""",

            'muscle gain': """**Muscle Building Plan:**
• Eat in a slight calorie surplus (200-300 calories above maintenance)
• Consume 1.6-2.2g protein per kg of body weight daily
• Train each muscle group 2-3 times per week with progressive overload
• Include compound exercises: squats, push-ups, rows, overhead press
• Get 7-9 hours of quality sleep for recovery""",

            'protein': """**Protein Guidelines:**
• Sedentary adults: 0.8g per kg of body weight
• Active individuals: 1.2-1.6g per kg  
• Strength athletes: 1.6-2.2g per kg
• Excellent sources: chicken, fish, eggs, Greek yogurt, cottage cheese, lentils, tofu, protein powder""",

            'cardio': """**Cardio Recommendations:**
• **Moderate intensity:** 150-300 minutes per week (brisk walking, cycling)
• **Vigorous intensity:** 75-150 minutes per week (running, HIIT)
• **Benefits:** Improves heart health, burns calories, boosts mood
• **Tip:** Include both steady-state and interval training for best results""",

            'beginner': """**Beginner Fitness Guide:**
• Start with 2-3 full-body workouts per week
• Focus on learning proper form with basic exercises
• Sample workout: Bodyweight squats (3x10), Push-ups (3x8-12), Plank (3x30s), Walking (20-30 mins)
• Gradually increase intensity and duration over 4-6 weeks
• Listen to your body and rest when needed""",

            'vegetables': """**Vegetables for Health:**
• Aim for 4-5 servings daily (1 serving = 1 cup raw or 1/2 cup cooked)
• Include variety: leafy greens, cruciferous, colorful vegetables
• Rich in vitamins, minerals, fiber, and antioxidants
• Help with weight management, digestion, and overall health
• Try roasting, steaming, or eating raw with healthy dips""",

            'gain weight': """**Healthy Weight Gain Approach:**
• Eat 300-500 calories above maintenance daily
• Focus on calorie-dense healthy foods: nuts, avocados, olive oil, whole grains
• Include protein with every meal for muscle building
• Strength train 3-4 times per week to build muscle, not just fat
• Be consistent and track your progress""",

            'motivation': """**Staying Motivated:**
• Set specific, measurable goals (e.g., "lose 5kg in 2 months")
• Track your progress with photos, measurements, and workout logs
• Find a workout buddy or join a fitness community
• Celebrate small victories along the way
• Remember why you started and focus on how good you feel after exercising""",

            'sleep': """**Sleep for Recovery:**
• Aim for 7-9 hours of quality sleep nightly
• Maintain consistent sleep and wake times
• Create a dark, cool, quiet sleep environment
• Avoid screens 1 hour before bedtime
• Sleep is crucial for muscle repair, hormone regulation, and performance""",

            'water': """**Hydration Guidelines:**
• Drink 2-3 liters of water daily
• Add 500ml for every hour of exercise
• Signs of dehydration: dark urine, fatigue, headaches
• Include water-rich foods: watermelon, cucumber, oranges
• Carry a water bottle with you throughout the day""",

            'breakfast': """**Healthy Breakfast Ideas:**
• Greek yogurt with berries and nuts
• Oatmeal with protein powder and banana
• Scrambled eggs with whole-grain toast and avocado
• Smoothie with protein, spinach, and frozen fruits
• Cottage cheese with peaches and walnuts"""
        }

        # Find matching response
        for key, response in responses.items():
            if key in message_lower:
                return response

        # Smart fallback responses based on keywords
        if any(word in message_lower for word in ['diet', 'eat', 'food', 'nutrition']):
            return """**Nutrition Basics:**
• Eat balanced meals with protein, carbs, and healthy fats
• Include colorful fruits and vegetables daily
• Stay hydrated with water throughout the day
• Choose whole foods over processed options
• Listen to your hunger and fullness cues"""

        elif any(word in message_lower for word in ['exercise', 'workout', 'train']):
            return """**Exercise Guidelines:**
• Include both cardio and strength training weekly
• Allow 48 hours recovery between strength sessions for same muscle groups
• Focus on proper form to prevent injuries
• Gradually increase intensity and duration
• Find activities you enjoy for long-term consistency"""

        elif any(word in message_lower for word in ['fat', 'belly', 'abs']):
            return """**Fat Loss Facts:**
• Spot reduction doesn't work - lose fat overall through diet and exercise
• Build core strength with planks, bird-dogs, and dead bugs
• Reduce processed foods and added sugars
• Be patient - sustainable fat loss takes time
• Focus on overall health, not just appearance"""

        # Default response
        default_responses = [
            "For best fitness results, combine consistent exercise with balanced nutrition and adequate recovery.",
            "A sustainable approach with gradual progress will help you achieve your fitness goals long-term.",
            "Remember that fitness is a journey - focus on building healthy habits that you can maintain.",
            "Consistency in your workout routine and nutrition plan is key to seeing lasting results."
        ]

        return random.choice(default_responses)

    def generate_workout_plan(self, user_profile: Dict[str, Any], available_exercises: List[Dict] = None) -> Dict[
        str, Any]:
        """Generate personalized mock workout plan"""
        goal = user_profile.get('fitness_goal', 'maintenance')
        days = user_profile.get('workout_days', 3)
        equipment = user_profile.get('available_equipment', ['bodyweight'])

        # Different plans based on goals
        if goal == 'weight_loss':
            focus = "Fat Burning & Cardio"
            exercises = [
                {"name": "Jumping Jacks", "sets": "3", "reps": "30-45", "rest": "30s"},
                {"name": "Bodyweight Squats", "sets": "3", "reps": "15-20", "rest": "45s"},
                {"name": "Push-ups", "sets": "3", "reps": "10-15", "rest": "45s"},
                {"name": "Mountain Climbers", "sets": "3", "reps": "20-30", "rest": "30s"}
            ]
        elif goal == 'muscle_gain':
            focus = "Strength & Hypertrophy"
            exercises = [
                {"name": "Push-ups", "sets": "4", "reps": "8-12", "rest": "60s"},
                {"name": "Bodyweight Squats", "sets": "4", "reps": "12-15", "rest": "60s"},
                {"name": "Plank", "sets": "3", "reps": "45-60s", "rest": "30s"},
                {"name": "Glute Bridges", "sets": "3", "reps": "15-20", "rest": "45s"}
            ]
        else:  # maintenance
            focus = "Full Body Fitness"
            exercises = [
                {"name": "Push-ups", "sets": "3", "reps": "10-15", "rest": "60s"},
                {"name": "Bodyweight Squats", "sets": "3", "reps": "15-20", "rest": "60s"},
                {"name": "Plank", "sets": "3", "reps": "30-45s", "rest": "30s"},
                {"name": "Lunges", "sets": "3", "reps": "10-12 each", "rest": "45s"}
            ]

        # Build weekly schedule
        schedule = {}
        for day in range(1, days + 1):
            if day % 2 == 1:  # Odd days
                schedule[f"day{day}"] = {
                    "focus": focus,
                    "exercises": exercises
                }
            else:  # Even days - active recovery
                schedule[f"day{day}"] = {
                    "focus": "Active Recovery & Mobility",
                    "exercises": [
                        {"name": "Walking or Light Jogging", "sets": "1", "reps": "20-30 mins", "rest": "0s"},
                        {"name": "Dynamic Stretching", "sets": "1", "reps": "10-15 mins", "rest": "0s"}
                    ]
                }

        return {
            "weekly_schedule": schedule,
            "duration": user_profile.get('workout_duration', 45),
            "intensity": "moderate",
            "notes": f"Customized for {goal} goal with {days} days per week"
        }

    def generate_diet_plan(self, user_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Generate personalized mock diet plan"""
        goal = user_profile.get('fitness_goal', 'maintenance')
        preference = user_profile.get('dietary_preference', 'omnivore')

        # Calorie targets based on goals
        calories = {
            'weight_loss': 1800,
            'muscle_gain': 2500,
            'maintenance': 2200
        }.get(goal, 2000)

        # Protein targets
        protein = {
            'weight_loss': 140,
            'muscle_gain': 180,
            'maintenance': 150
        }.get(goal, 150)

        # Base meal plan
        meal_plan = {
            "breakfast": [
                {"food": "Oatmeal with berries and nuts", "portion": "1 bowl", "calories": 400}
            ],
            "lunch": [
                {"food": "Grilled protein with quinoa and vegetables", "portion": "1 plate", "calories": 550}
            ],
            "dinner": [
                {"food": "Baked fish with sweet potato and greens", "portion": "1 plate", "calories": 500}
            ],
            "snacks": [
                {"food": "Greek yogurt with honey", "portion": "1 cup", "calories": 150},
                {"food": "Apple with almond butter", "portion": "1 medium", "calories": 200}
            ]
        }

        # Adjust for dietary preferences
        if preference == 'vegetarian':
            meal_plan["lunch"][0]["food"] = "Lentil curry with brown rice"
            meal_plan["dinner"][0]["food"] = "Tofu stir-fry with vegetables"
        elif preference == 'vegan':
            meal_plan["breakfast"][0]["food"] = "Smoothie bowl with plant protein"
            meal_plan["lunch"][0]["food"] = "Chickpea and vegetable salad"
            meal_plan["dinner"][0]["food"] = "Vegetable curry with quinoa"
            meal_plan["snacks"][0]["food"] = "Hummus with vegetable sticks"

        return {
            "daily_calories": calories,
            "macronutrients": {
                "protein_grams": protein,
                "carbs_grams": 200,
                "fat_grams": 70
            },
            "meal_plan": meal_plan,
            "hydration": "Drink 2-3 liters of water daily",
            "notes": f"Customized for {goal} with {preference} preference"
        }