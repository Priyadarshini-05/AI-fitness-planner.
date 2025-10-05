import chromadb
from chromadb.config import Settings
import json
import os
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


class VectorDBService:
    def __init__(self, db_path: str = "./data/chroma_db"):
        try:
            # Create directory if it doesn't exist
            os.makedirs(db_path, exist_ok=True)

            self.client = chromadb.PersistentClient(path=db_path)

            # Clear existing collections to avoid duplicates
            try:
                self.client.delete_collection("exercises")
            except:
                pass
            try:
                self.client.delete_collection("fitness_knowledge")
            except:
                pass

            self.exercise_collection = self.client.get_or_create_collection(
                name="exercises",
                metadata={"description": "Exercise database with vector embeddings"}
            )
            self.fitness_knowledge_collection = self.client.get_or_create_collection(
                name="fitness_knowledge",
                metadata={"description": "Fitness and nutrition knowledge base"}
            )

            logger.info("Vector database initialized successfully")
            self.initialize_sample_data()

        except Exception as e:
            logger.error(f"Error initializing vector database: {str(e)}")
            raise

    def initialize_sample_data(self):
        """Initialize with sample exercise data"""
        try:
            sample_exercises = [
                {
                    "id": "ex1",
                    "name": "Push-ups",
                    "description": "Bodyweight exercise for chest, shoulders, and triceps",
                    "muscle_group": "chest",
                    "equipment": "bodyweight",
                    "difficulty": "beginner",
                    "instructions": "Start in plank position. Lower body until chest nearly touches floor. Push back up to starting position.",
                    "calories_burned": 8.0
                },
                {
                    "id": "ex2",
                    "name": "Squats",
                    "description": "Compound exercise for legs and glutes",
                    "muscle_group": "legs",
                    "equipment": "bodyweight",
                    "difficulty": "beginner",
                    "instructions": "Stand with feet shoulder-width apart. Lower hips back and down. Keep chest up and back straight. Return to starting position.",
                    "calories_burned": 10.0
                },
                {
                    "id": "ex3",
                    "name": "Plank",
                    "description": "Core strengthening exercise",
                    "muscle_group": "core",
                    "equipment": "bodyweight",
                    "difficulty": "beginner",
                    "instructions": "Start in push-up position. Rest on forearms. Keep body straight. Hold position.",
                    "calories_burned": 5.0
                }
            ]

            documents = []
            metadatas = []
            ids = []

            for ex in sample_exercises:
                # Create document text
                doc_text = f"{ex['name']}. {ex['description']}. Instructions: {ex['instructions']}"
                documents.append(doc_text)

                # Create metadata - convert lists to strings
                metadata = {
                    "name": ex["name"],
                    "muscle_group": ex["muscle_group"],
                    "equipment": ex["equipment"],
                    "difficulty": ex["difficulty"],
                    "calories_burned": ex["calories_burned"]
                }
                metadatas.append(metadata)
                ids.append(ex["id"])

            self.exercise_collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )

            # Initialize fitness knowledge with unique IDs
            fitness_knowledge = [
                "To lose weight, maintain a calorie deficit of 500-1000 calories per day",
                "For muscle gain, consume 1.6-2.2 grams of protein per kg of body weight",
                "Stay hydrated by drinking at least 2-3 liters of water daily",
                "Include both cardio and strength training in your fitness routine",
                "Get 7-9 hours of quality sleep for optimal recovery and performance"
            ]

            knowledge_docs = []
            knowledge_metas = []
            knowledge_ids = []

            for i, tip in enumerate(fitness_knowledge):
                knowledge_docs.append(tip)
                knowledge_metas.append({"type": "fitness_tip", "category": "general"})
                knowledge_ids.append(f"knowledge_{i}")

            self.fitness_knowledge_collection.add(
                documents=knowledge_docs,
                metadatas=knowledge_metas,
                ids=knowledge_ids
            )

            logger.info("Sample data initialized successfully")

        except Exception as e:
            logger.error(f"Error initializing sample data: {str(e)}")

    def load_exercises_from_json(self, json_file_path: str):
        """Load exercises from JSON file into vector database"""
        try:
            if not os.path.exists(json_file_path):
                logger.warning(f"JSON file not found: {json_file_path}")
                return

            with open(json_file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)

            exercises = data.get('exercises', [])

            documents = []
            metadatas = []
            ids = []

            for exercise in exercises:
                # Create document text from exercise data
                doc_text = f"{exercise['name']}. {exercise['description']}. "
                doc_text += f"Muscle group: {exercise['muscle_group']}. "
                doc_text += f"Equipment: {exercise['equipment']}. "
                doc_text += f"Difficulty: {exercise['difficulty']}. "

                # Convert instructions list to string
                instructions_text = ". ".join(exercise.get('instructions', []))
                doc_text += f"Instructions: {instructions_text}"

                documents.append(doc_text)

                # Create metadata - ensure all values are strings, numbers, or booleans
                metadata = {
                    "name": str(exercise['name']),
                    "muscle_group": str(exercise['muscle_group']),
                    "equipment": str(exercise['equipment']),
                    "difficulty": str(exercise['difficulty']),
                    "calories_burned": float(exercise['calories_burned'])
                }
                metadatas.append(metadata)
                ids.append(exercise['id'])

            # Clear existing data and add new
            self.exercise_collection.delete(where={})
            self.exercise_collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )

            logger.info(f"Loaded {len(exercises)} exercises into vector database")

        except Exception as e:
            logger.error(f"Error loading exercises from JSON: {str(e)}")

    def load_fitness_data_from_json(self, json_file_path: str):
        """Load fitness knowledge from JSON file"""
        try:
            if not os.path.exists(json_file_path):
                logger.warning(f"JSON file not found: {json_file_path}")
                return

            with open(json_file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)

            # Load fitness tips with unique IDs
            fitness_tips = data.get('fitness_tips', [])
            tip_documents = [tip['content'] for tip in fitness_tips]
            tip_metadatas = [{"type": "fitness_tip", "category": tip['category']} for tip in fitness_tips]
            tip_ids = [f"knowledge_tip_{i}" for i in range(len(fitness_tips))]

            # Clear existing data and add new
            self.fitness_knowledge_collection.delete(where={})
            self.fitness_knowledge_collection.add(
                documents=tip_documents,
                metadatas=tip_metadatas,
                ids=tip_ids
            )

            logger.info(f"Loaded {len(fitness_tips)} fitness tips into vector database")

        except Exception as e:
            logger.error(f"Error loading fitness data from JSON: {str(e)}")

    def search_exercises(self, query: str, filters: Dict[str, Any] = None, n_results: int = 10) -> List[Dict]:
        """Search exercises based on query and filters"""
        try:
            if not query.strip():
                # If no query, return some random exercises
                results = self.exercise_collection.get()
                if results['ids']:
                    # Return all exercises if no specific query
                    exercises = []
                    for i in range(min(len(results['ids']), n_results)):
                        exercise = {
                            'document': results['documents'][i],
                            'metadata': results['metadatas'][i],
                            'id': results['ids'][i]
                        }
                        exercises.append(exercise)
                    return exercises
                return []

            # Perform search with the query
            results = self.exercise_collection.query(
                query_texts=[query],
                n_results=n_results,
                where=filters if filters else {}
            )

            exercises = []
            if results['documents'] and len(results['documents'][0]) > 0:
                for i in range(len(results['documents'][0])):
                    exercise = {
                        'document': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i],
                        'id': results['ids'][0][i],
                        'distance': results['distances'][0][i] if results['distances'] else 0
                    }
                    exercises.append(exercise)

            return exercises
        except Exception as e:
            logger.error(f"Error searching exercises: {str(e)}")
            # Return sample exercises as fallback
            return self._get_sample_exercises()

    def _get_sample_exercises(self) -> List[Dict]:
        """Return sample exercises when search fails"""
        return [
            {
                'id': 'sample_1',
                'metadata': {
                    'name': 'Push-ups',
                    'muscle_group': 'chest',
                    'equipment': 'bodyweight',
                    'difficulty': 'beginner',
                    'calories_burned': 8.0
                },
                'document': 'Push-ups. Bodyweight exercise for chest, shoulders, and triceps.'
            },
            {
                'id': 'sample_2',
                'metadata': {
                    'name': 'Squats',
                    'muscle_group': 'legs',
                    'equipment': 'bodyweight',
                    'difficulty': 'beginner',
                    'calories_burned': 10.0
                },
                'document': 'Squats. Compound exercise for legs and glutes.'
            },
            {
                'id': 'sample_3',
                'metadata': {
                    'name': 'Plank',
                    'muscle_group': 'core',
                    'equipment': 'bodyweight',
                    'difficulty': 'beginner',
                    'calories_burned': 5.0
                },
                'document': 'Plank. Core strengthening exercise.'
            }
        ]

    def get_fitness_advice(self, query: str, n_results: int = 3) -> List[str]:
        """Get fitness advice from knowledge base"""
        try:
            results = self.fitness_knowledge_collection.query(
                query_texts=[query],
                n_results=n_results
            )
            return results['documents'][0] if results['documents'] else []
        except Exception as e:
            logger.error(f"Error getting fitness advice: {str(e)}")
            return []