import streamlit as st
import requests
import json
import uuid
from datetime import datetime
import time

# API configuration
API_BASE_URL = "http://localhost:8000/api/v1"


class FitnessApp:
    def __init__(self):
        self.setup_page()

    def setup_page(self):
        st.set_page_config(
            page_title="AI Fitness Planner",
            page_icon="💪",
            layout="wide",
            initial_sidebar_state="expanded"
        )

        st.markdown("""
            <style>
            .main-header {
                font-size: 3rem;
                color: #1f77b4;
                text-align: center;
                margin-bottom: 2rem;
            }
            .sub-header {
                font-size: 1.5rem;
                color: #ff7f0e;
                margin-bottom: 1rem;
            }
            .plan-card {
                padding: 1.5rem;
                border-radius: 10px;
                border: 1px solid #ddd;
                margin: 1rem 0;
                background-color: #f9f9f9;
            }
            .chat-user {
                background-color: #e3f2fd;
                padding: 0.5rem;
                border-radius: 10px;
                margin: 0.5rem 0;
            }
            .chat-bot {
                background-color: #f3e5f5;
                padding: 0.5rem;
                border-radius: 10px;
                margin: 0.5rem 0;
            }
            </style>
        """, unsafe_allow_html=True)

    def run(self):
        st.markdown('<h1 class="main-header">💪 AI Fitness Planner</h1>', unsafe_allow_html=True)

        # Sidebar for navigation
        st.sidebar.title("Navigation")
        app_mode = st.sidebar.selectbox(
            "Choose a section",
            ["🏠 Home", "👤 Create Profile", "🏋️ Workout Plan", "🍎 Diet Plan", "💬 Chat with Coach", "📊 Progress Tracking"]
        )

        if app_mode == "🏠 Home":
            self.show_home()
        elif app_mode == "👤 Create Profile":
            self.show_profile_creation()
        elif app_mode == "🏋️ Workout Plan":
            self.show_workout_plan()
        elif app_mode == "🍎 Diet Plan":
            self.show_diet_plan()
        elif app_mode == "💬 Chat with Coach":
            self.show_chat()
        elif app_mode == "📊 Progress Tracking":
            self.show_progress_tracking()

    def show_home(self):
        st.markdown("""
        ## Welcome to Your AI Fitness Coach! 🎯

        This intelligent fitness planner creates personalized workout and diet plans 
        based on your goals, preferences, and health data.

        ### What you can do:
        - ✅ Create your personalized fitness profile
        - 🏋️ Generate custom workout plans
        - 🍎 Get personalized diet recommendations  
        - 💬 Chat with AI fitness coach
        - 📊 Track your progress over time

        ### Get Started:
        1. Go to **Create Profile** to set up your fitness profile
        2. Generate your **Workout Plan** and **Diet Plan**
        3. Use **Chat with Coach** for any questions
        4. Track your progress in **Progress Tracking**
        """)

        col1, col2, col3 = st.columns(3)

        with col1:
            st.info("**Personalized Plans**\n\nAI-generated workouts and diets tailored to your goals")

        with col2:
            st.success("**Adaptive Learning**\n\nPlans evolve based on your progress and feedback")

        with col3:
            st.warning("**Expert Guidance**\n\n24/7 access to AI fitness coach for all your questions")

    def show_profile_creation(self):
        st.markdown('<h2 class="sub-header">👤 Create Your Fitness Profile</h2>', unsafe_allow_html=True)

        with st.form("user_profile_form"):
            col1, col2 = st.columns(2)

            with col1:
                age = st.number_input("Age", min_value=15, max_value=100, value=25)
                gender = st.selectbox("Gender", ["male", "female", "other"])
                height = st.number_input("Height (cm)", min_value=100.0, max_value=250.0, value=170.0)
                weight = st.number_input("Weight (kg)", min_value=30.0, max_value=300.0, value=70.0)
                fitness_goal = st.selectbox(
                    "Fitness Goal",
                    ["weight_loss", "muscle_gain", "maintenance", "endurance", "flexibility"]
                )

            with col2:
                activity_level = st.selectbox(
                    "Activity Level",
                    ["sedentary", "lightly_active", "moderately_active", "very_active", "extremely_active"]
                )
                dietary_preference = st.selectbox(
                    "Dietary Preference",
                    ["vegetarian", "vegan", "omnivore", "keto", "paleo", "gluten_free"]
                )
                workout_days = st.slider("Workout Days per Week", 1, 7, 3)
                workout_duration = st.slider("Workout Duration (minutes)", 15, 180, 45)

                health_conditions = st.text_input("Health Conditions (comma separated)", "")
                allergies = st.text_input("Allergies (comma separated)", "")
                equipment = st.text_input("Available Equipment (comma separated)", "bodyweight")

            # Fixed: Remove key parameter from form_submit_button
            submitted = st.form_submit_button("Create Profile")

            if submitted:
                profile_data = {
                    "age": age,
                    "gender": gender,
                    "height": height,
                    "weight": weight,
                    "fitness_goal": fitness_goal,
                    "activity_level": activity_level,
                    "dietary_preference": dietary_preference,
                    "health_conditions": [h.strip() for h in health_conditions.split(",") if h.strip()],
                    "allergies": [a.strip() for a in allergies.split(",") if a.strip()],
                    "available_equipment": [e.strip() for e in equipment.split(",") if e.strip()],
                    "workout_days": workout_days,
                    "workout_duration": workout_duration
                }

                try:
                    response = requests.post(f"{API_BASE_URL}/user/profile", json=profile_data)
                    if response.status_code == 200:
                        result = response.json()
                        st.session_state.user_profile = profile_data
                        st.session_state.user_id = result.get("user_id")

                        # Display calculations safely
                        calculations = result.get("calculations", {})
                        st.success("Profile created successfully!")

                        # Show calculations in a nice format
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("BMR", f"{calculations.get('bmr', 0):.0f} kcal")
                        with col2:
                            st.metric("TDEE", f"{calculations.get('tdee', 0):.0f} kcal")
                        with col3:
                            st.metric("Target Calories", f"{calculations.get('recommended_calories', 0):.0f} kcal")

                    else:
                        st.error(f"Error creating profile: {response.text}")
                except Exception as e:
                    st.error(f"Connection error: {str(e)}")
                    st.info("Please make sure the backend server is running on localhost:8000")

    def show_workout_plan(self):
        st.markdown('<h2 class="sub-header">🏋️ Your Workout Plan</h2>', unsafe_allow_html=True)

        if 'user_profile' not in st.session_state:
            st.warning("Please create your profile first in the 'Create Profile' section.")
            return

        # Generate Workout Plan button
        if st.button("Generate Workout Plan"):
            with st.spinner("Creating your personalized workout plan..."):
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/workout/generate",
                        json=st.session_state.user_profile
                    )

                    if response.status_code == 200:
                        result = response.json()
                        st.session_state.workout_plan = result["plan"]
                        st.success("Workout plan generated successfully!")

                        # Rerun to display the plan immediately
                        st.rerun()
                    else:
                        st.error(f"Error generating workout plan: {response.text}")
                except Exception as e:
                    st.error(f"Connection error: {str(e)}")

        # Display existing workout plan
        if 'workout_plan' in st.session_state:
            self.display_workout_plan(st.session_state.workout_plan)

    def display_workout_plan(self, plan):
        st.markdown(f"### 📅 Weekly Schedule ({plan.get('duration', 45)} minutes per session)")

        # Create expanders without key parameter
        weekly_schedule = plan.get('weekly_schedule', {})
        day_keys = list(weekly_schedule.keys())

        for i, day in enumerate(day_keys):
            schedule = weekly_schedule[day]
            # Use a unique container to simulate expander behavior
            with st.container():
                st.markdown(f"**{day.title()} - {schedule.get('focus', 'Workout')}**")

                if 'exercises' in schedule:
                    for j, exercise in enumerate(schedule['exercises']):
                        col1, col2, col3, col4 = st.columns([3, 1, 1, 2])
                        with col1:
                            st.write(f"**{exercise.get('name', 'Exercise')}**")
                        with col2:
                            st.write(f"Sets: {exercise.get('sets', 'N/A')}")
                        with col3:
                            st.write(f"Reps: {exercise.get('reps', 'N/A')}")
                        with col4:
                            st.write(f"Rest: {exercise.get('rest', 'N/A')}")

                if 'notes' in schedule:
                    st.info(f"**Notes:** {schedule['notes']}")

                st.markdown("---")

        # Exercise search section - IMPROVED VERSION
        st.markdown("### 💪 Exercise Database")

        # Use columns to create a search section
        col1, col2 = st.columns([3, 1])
        with col1:
            search_query = st.text_input("Search exercises", "chest", key="exercise_search_input")
        with col2:
            st.write("")  # Spacer
            st.write("")  # Spacer
            search_clicked = st.button("Search Exercises", key="search_exercises_btn")

        # Show some sample exercises by default
        if not search_clicked:
            st.info("💡 Try searching for: 'chest', 'legs', 'cardio', 'beginner', or 'bodyweight'")

        if search_clicked or search_query:
            try:
                response = requests.get(
                    f"{API_BASE_URL}/exercises/search",
                    params={
                        "query": search_query,
                        "limit": 10
                    }
                )

                if response.status_code == 200:
                    results = response.json()
                    exercises = results["results"]

                    if exercises:
                        st.success(f"🎯 Found {len(exercises)} exercises for '{search_query}'")

                        for i, exercise in enumerate(exercises):
                            with st.container():
                                metadata = exercise.get('metadata', {})

                                col1, col2 = st.columns([3, 1])
                                with col1:
                                    st.write(f"**{metadata.get('name', 'Exercise')}**")
                                    st.write(f"*{exercise.get('document', '')[:100]}...*")
                                with col2:
                                    st.write(f"**Muscle:** {metadata.get('muscle_group', 'N/A')}")
                                    st.write(f"**Difficulty:** {metadata.get('difficulty', 'N/A')}")

                                col3, col4 = st.columns([2, 1])
                                with col3:
                                    st.write(f"**Equipment:** {metadata.get('equipment', 'N/A')}")
                                with col4:
                                    calories = metadata.get('calories_burned', 'N/A')
                                    st.write(f"**Calories/min:** {calories}")

                                if i < len(exercises) - 1:
                                    st.markdown("---")
                    else:
                        st.warning(
                            f"🤷 No exercises found for '{search_query}'. Try: chest, legs, cardio, or bodyweight")

                        # Show sample exercises when no results
                        st.info("💪 **Sample Exercises:**")
                        sample_exercises = [
                            {"name": "Push-ups", "muscle": "chest", "equipment": "bodyweight"},
                            {"name": "Squats", "muscle": "legs", "equipment": "bodyweight"},
                            {"name": "Plank", "muscle": "core", "equipment": "bodyweight"},
                            {"name": "Lunges", "muscle": "legs", "equipment": "bodyweight"}
                        ]

                        for sample in sample_exercises:
                            col1, col2, col3 = st.columns([2, 1, 1])
                            with col1:
                                st.write(f"• **{sample['name']}**")
                            with col2:
                                st.write(f"Muscle: {sample['muscle']}")
                            with col3:
                                st.write(f"Equipment: {sample['equipment']}")

                else:
                    st.error("❌ Error searching exercises. Please try again.")

            except Exception as e:
                st.error(f"❌ Connection error: {str(e)}")
                st.info("Please make sure the backend server is running on localhost:8000")

    def show_diet_plan(self):
        st.markdown('<h2 class="sub-header">🍎 Your Diet Plan</h2>', unsafe_allow_html=True)

        if 'user_profile' not in st.session_state:
            st.warning("Please create your profile first in the 'Create Profile' section.")
            return

        # Generate Diet Plan button
        if st.button("Generate Diet Plan"):
            with st.spinner("Creating your personalized diet plan..."):
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/diet/generate",
                        json=st.session_state.user_profile
                    )

                    if response.status_code == 200:
                        result = response.json()
                        st.session_state.diet_plan = result["plan"]
                        st.success("Diet plan generated successfully!")
                        st.rerun()
                    else:
                        st.error(f"Error generating diet plan: {response.text}")
                except Exception as e:
                    st.error(f"Connection error: {str(e)}")

        # Display existing diet plan
        if 'diet_plan' in st.session_state:
            self.display_diet_plan(st.session_state.diet_plan)

    def display_diet_plan(self, plan):
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Daily Calories", f"{plan.get('daily_calories', 0)} kcal")

        with col2:
            protein = plan['macronutrients'].get('protein_grams', 0)
            st.metric("Protein", f"{protein}g")

        with col3:
            carbs = plan['macronutrients'].get('carbs_grams', 0)
            fat = plan['macronutrients'].get('fat_grams', 0)
            st.metric("Carbs / Fat", f"{carbs}g / {fat}g")

        st.markdown("### 🍽️ Daily Meal Plan")

        # Display meals without expanders
        meal_plan = plan.get('meal_plan', {})
        for meal_time, meals in meal_plan.items():
            st.markdown(f"**{meal_time.title()}**")

            for j, meal in enumerate(meals):
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.write(f"• {meal.get('food', 'Food item')}")
                    st.write(f"  Portion: {meal.get('portion', 'N/A')}")
                with col2:
                    st.write(f"**{meal.get('calories', 0)} kcal**")

            st.write("")  # Add some space between meals

        if 'hydration' in plan:
            st.info(f"💧 **Hydration:** {plan['hydration']}")

        if 'weekly_variations' in plan:
            st.info(f"🔄 **Weekly Variations:** {plan['weekly_variations']}")

    def show_chat(self):
        st.markdown('<h2 class="sub-header">💬 Chat with Your AI Fitness Coach</h2>', unsafe_allow_html=True)

        # Initialize session state for chat
        if 'user_id' not in st.session_state:
            st.session_state.user_id = str(uuid.uuid4())
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []

        # Display chat history in a scrollable container
        st.markdown("#### Conversation History")

        # Create a container for chat history with better styling
        chat_history_container = st.container()

        with chat_history_container:
            if not st.session_state.chat_history:
                st.info("""
                💬 **Welcome to your AI Fitness Coach!** 

                I'm here to help you with:
                • Workout routines and exercises
                • Nutrition and diet plans  
                • Weight management (loss/gain)
                • Fitness motivation and tips
                • Healthy lifestyle advice

                **Try asking me:**
                "How can I lose weight effectively?"
                "What's a good workout for beginners?"
                "How much protein should I eat daily?"
                """)
            else:
                # Display all messages with clear formatting
                for i, message in enumerate(st.session_state.chat_history):
                    if message['is_user']:
                        # User message - blue background, right aligned
                        st.markdown(
                            f"""
                            <div style='
                                background: linear-gradient(135deg, #e3f2fd, #bbdefb);
                                padding: 12px 16px;
                                border-radius: 18px;
                                margin: 8px 0;
                                border: 1px solid #90caf9;
                                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                            '>
                                <div style='font-weight: bold; color: #1565c0; margin-bottom: 4px;'>You</div>
                                <div style='color: #0d47a1;'>{message['message']}</div>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )
                    else:
                        # AI message - purple background, left aligned
                        st.markdown(
                            f"""
                            <div style='
                                background: linear-gradient(135deg, #f3e5f5, #e1bee7);
                                padding: 12px 16px;
                                border-radius: 18px;
                                margin: 8px 0;
                                border: 1px solid #ce93d8;
                                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                            '>
                                <div style='font-weight: bold; color: #7b1fa2; margin-bottom: 4px;'>🤖 Coach</div>
                                <div style='color: #4a148c; white-space: pre-line;'>{message['message']}</div>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

        st.markdown("---")

        # Chat input section
        st.markdown("#### Send a Message")

        # Use a form for better message handling
        with st.form("chat_form", clear_on_submit=True):
            user_input = st.text_area(
                "Type your fitness question here...",
                height=100,
                key="chat_input",
                placeholder="Examples:\n• How can I build muscle?\n• What's a good pre-workout meal?\n• How do I stay motivated?\n• Best exercises for weight loss?"
            )

            col1, col2 = st.columns([1, 1])
            with col1:
                send_message = st.form_submit_button("📤 Send Message")
            with col2:
                clear_chat = st.form_submit_button("🗑️ Clear Chat")

        # Handle form submissions
        if send_message and user_input.strip():
            self.handle_chat_message(user_input.strip())
            # Use experimental_rerun to ensure messages display immediately
            st.rerun()

        if clear_chat:
            st.session_state.chat_history = []
            st.rerun()

        # Sample questions for quick start
        st.markdown("---")
        st.markdown("#### 💡 Quick Questions")

        sample_questions = [
            "How can I lose weight effectively?",
            "What's a good workout for beginners?",
            "How much protein should I eat daily?",
            "What are some healthy snack options?",
            "How do I improve my running endurance?",
            "How to gain weight with healthy foods?"
        ]

        # Display sample questions as buttons in a grid
        cols = st.columns(2)
        for i, question in enumerate(sample_questions):
            with cols[i % 2]:
                if st.button(question, key=f"sample_q_{i}"):
                    self.handle_chat_message(question)
                    st.rerun()

    def handle_chat_message(self, message: str):
        """Handle sending and receiving chat messages"""
        # Add user message to history immediately
        st.session_state.chat_history.append({
            "message": message,
            "is_user": True,
            "timestamp": datetime.now().isoformat()
        })

        # Show loading state
        with st.spinner("🤔 Coach is thinking..."):
            try:
                # Send message to backend
                response = requests.post(
                    f"{API_BASE_URL}/chat/{st.session_state.user_id}",
                    json={"message": message},
                    timeout=30
                )

                if response.status_code == 200:
                    result = response.json()
                    ai_response = result["response"]

                    # Add AI response to history
                    st.session_state.chat_history.append({
                        "message": ai_response,
                        "is_user": False,
                        "timestamp": result.get("timestamp", datetime.now().isoformat())
                    })

                    st.success("✅ Response received!")

                else:
                    error_msg = "Sorry, I'm having trouble connecting right now. Please try again."
                    st.session_state.chat_history.append({
                        "message": error_msg,
                        "is_user": False,
                        "timestamp": datetime.now().isoformat()
                    })
                    st.error("Error getting response from coach")

            except requests.exceptions.ConnectionError:
                error_msg = "❌ Cannot connect to the server. Please make sure the backend is running on localhost:8000"
                st.session_state.chat_history.append({
                    "message": error_msg,
                    "is_user": False,
                    "timestamp": datetime.now().isoformat()
                })
                st.error(error_msg)

            except Exception as e:
                error_msg = f"⚠️ An unexpected error occurred. Please try again."
                st.session_state.chat_history.append({
                    "message": error_msg,
                    "is_user": False,
                    "timestamp": datetime.now().isoformat()
                })
                st.error(f"Error: {str(e)}")


    def show_progress_tracking(self):
        st.markdown('<h2 class="sub-header">📊 Progress Tracking</h2>', unsafe_allow_html=True)

        if 'user_profile' not in st.session_state:
            st.warning("Please create your profile first in the 'Create Profile' section.")
            return

        with st.form("progress_form"):
            current_weight = st.number_input("Current Weight (kg)", min_value=30.0, max_value=300.0, value=70.0)

            st.markdown("#### Body Measurements (optional)")
            col1, col2, col3 = st.columns(3)
            with col1:
                chest = st.number_input("Chest (cm)", value=95.0)
            with col2:
                waist = st.number_input("Waist (cm)", value=80.0)
            with col3:
                hips = st.number_input("Hips (cm)", value=95.0)

            notes = st.text_area("Progress Notes",
                                 placeholder="Any notes about your progress, energy levels, or challenges...")

            # Fixed: Remove key parameter from form_submit_button
            submitted = st.form_submit_button("Track Progress")

            if submitted:
                measurements = {
                    "chest": chest,
                    "waist": waist,
                    "hips": hips
                }

                try:
                    user_id = st.session_state.get('user_id')

                    # Prepare request data
                    request_data = {
                        "profile_data": st.session_state.user_profile,
                        "current_weight": current_weight,
                        "measurements": measurements,
                        "user_id": user_id,
                        "notes": notes
                    }

                    response = requests.post(
                        f"{API_BASE_URL}/progress/track",
                        json=request_data  # Send as JSON in request body
                    )

                    if response.status_code == 200:
                        result = response.json()
                        st.success("Progress tracked successfully!")

                        progress = result["progress"]

                        # Display progress metrics
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Initial Weight", f"{progress['initial_weight']} kg")
                        with col2:
                            st.metric("Current Weight", f"{progress['current_weight']} kg")
                        with col3:
                            change = progress['weight_change']
                            st.metric("Weight Change", f"{change:+.1f} kg", delta=f"{change:+.1f} kg")

                        # Display recommendations
                        if progress.get('recommendations'):
                            st.markdown("### 📈 Recommendations")
                            for recommendation in progress['recommendations']:
                                st.write(f"• {recommendation}")

                        # Show measurements if provided
                        if any(measurements.values()):
                            st.markdown("### 📏 Body Measurements")
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.metric("Chest", f"{measurements['chest']} cm")
                            with col2:
                                st.metric("Waist", f"{measurements['waist']} cm")
                            with col3:
                                st.metric("Hips", f"{measurements['hips']} cm")

                    else:
                        st.error(f"Error tracking progress: {response.text}")
                except Exception as e:
                    st.error(f"Connection error: {str(e)}")
                    st.info("Please make sure the backend server is running on localhost:8000")

        # Show progress history if available
        if 'user_id' in st.session_state:
            try:
                response = requests.get(f"{API_BASE_URL}/progress/{st.session_state.user_id}")
                if response.status_code == 200:
                    history_data = response.json()
                    if history_data['progress_history']:
                        st.markdown("---")
                        st.markdown("### 📋 Progress History")

                        # Display last 5 entries in a nice format
                        for i, progress in enumerate(reversed(history_data['progress_history'][-5:])):
                            with st.container():
                                # Format timestamp
                                timestamp = progress.get('timestamp', 'Unknown date')
                                if 'T' in timestamp:
                                    date_part = timestamp.split('T')[0]
                                else:
                                    date_part = timestamp

                                col1, col2, col3 = st.columns([2, 1, 1])
                                with col1:
                                    st.write(f"**{date_part}**")
                                    if progress.get('notes'):
                                        st.write(f"*{progress['notes']}*")
                                with col2:
                                    st.write(f"**Weight:** {progress.get('current_weight')} kg")
                                with col3:
                                    change = progress.get('weight_change', 0)
                                    st.write(f"**Change:** {change:+.1f} kg")

                                # Show measurements if available
                                measurements = progress.get('measurements', {})
                                if any(measurements.values()):
                                    meas_col1, meas_col2, meas_col3 = st.columns(3)
                                    with meas_col1:
                                        if measurements.get('chest'):
                                            st.write(f"Chest: {measurements['chest']} cm")
                                    with meas_col2:
                                        if measurements.get('waist'):
                                            st.write(f"Waist: {measurements['waist']} cm")
                                    with meas_col3:
                                        if measurements.get('hips'):
                                            st.write(f"Hips: {measurements['hips']} cm")

                                if i < len(history_data['progress_history'][-5:]) - 1:
                                    st.markdown("---")
                    else:
                        st.info("No progress history yet. Track your first progress above!")
                else:
                    st.error("Error loading progress history")
            except Exception as e:
                st.error(f"Error loading progress history: {str(e)}")


def main():
    app = FitnessApp()
    app.run()


if __name__ == "__main__":
    main()