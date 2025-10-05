import os
import sys
import logging

# Add the parent directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Now import your modules
try:
    from app.api.endpoints import router as api_router
    from app.services.vector_db import VectorDBService

    logger.info("✅ Successfully imported all modules")
except ImportError as e:
    logger.error(f"❌ Import error: {e}")
    logger.error("Current Python path: %s", sys.path)
    raise

app = FastAPI(
    title="AI Fitness Planner API",
    description="Personalized workout and diet plans with AI",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api/v1")


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    try:
        vector_db = VectorDBService()

        # Load data from JSON files if they exist
        exercises_json_path = "data/exercises.json"
        fitness_json_path = "data/fitness_data.json"

        if os.path.exists(exercises_json_path):
            logger.info("📥 Loading exercises from JSON file...")
            vector_db.load_exercises_from_json(exercises_json_path)
        else:
            logger.info("📝 Using sample exercise data")

        if os.path.exists(fitness_json_path):
            logger.info("📥 Loading fitness data from JSON file...")
            vector_db.load_fitness_data_from_json(fitness_json_path)
        else:
            logger.info("📝 Using sample fitness knowledge")

        print("🎯 AI Fitness Planner API started successfully!")
        print("💡 Chat feature uses intelligent mock responses")
        print("🔧 Gemini API: Not required for basic functionality")
        print("🌐 API Documentation: http://localhost:8000/docs")
        print("🎨 Frontend: http://localhost:8501")

    except Exception as e:
        logger.error(f"❌ Startup error: {str(e)}")
        print(f"❌ Startup error: {str(e)}")


@app.get("/")
async def root():
    return {
        "message": "AI Fitness Planner API",
        "status": "running",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "AI Fitness Planner API",
        "timestamp": "2024-01-01T00:00:00Z"  # You can make this dynamic if needed
    }


@app.get("/info")
async def api_info():
    return {
        "name": "AI Fitness Planner",
        "version": "1.0.0",
        "description": "Personalized workout and diet plans with AI",
        "endpoints": {
            "user_profile": "/api/v1/user/profile",
            "workout_plan": "/api/v1/workout/generate",
            "diet_plan": "/api/v1/diet/generate",
            "chat": "/api/v1/chat/{user_id}",
            "progress": "/api/v1/progress/track"
        }
    }


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)