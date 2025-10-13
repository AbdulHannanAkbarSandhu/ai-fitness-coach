# main.py - FastAPI backend for AI Fitness Coach
import os
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import asyncio
import uvicorn
from datetime import datetime
import logging
import json
# Import our custom modules
from middleware.auth import verify_token, verify_token_optional, check_rate_limit, get_demo_token
from utils.error_handling import setup_logging, error_handler, log_requests, AppError, validate_user_input, validate_user_id
from rag_system.core import FitnessRAGSystem
from agents.core import AgentOrchestrator

# Setup logging after importing
setup_logging(os.getenv("LOG_LEVEL", "INFO"))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Fitness Coach API",
    description="Multi-agent fitness coaching system with RAG",
    version="1.0.0"
)
app.add_exception_handler(AppError, error_handler.handle_app_error)
app.add_exception_handler(HTTPException, error_handler.handle_http_exception)
app.add_exception_handler(Exception, error_handler.handle_generic_exception)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.middleware("http")(log_requests)
# Global instances (will be initialized on startup)
rag_system = None
orchestrator = None


@app.on_event("startup")
async def startup_event():
    """Initialize all components on startup"""
    global rag_system, orchestrator

    logger.info("Initializing AI Fitness Coach system...")

    # Initialize RAG system
    logger.info("Setting up RAG system...")
    rag_system = FitnessRAGSystem()

    # Load real exercise data instead of sample data
    from data.exercise_loader import ExerciseLoader

    try:
        logger.info("Loading comprehensive exercise database...")
        with open('data/exercises_processed.json', 'r') as f:
            exercises = json.load(f)

        loader = ExerciseLoader(rag_system)
        success = loader.load_exercises_to_rag(exercises)

        if success:
            logger.info(f"Successfully loaded {len(exercises)} exercises!")
        else:
            logger.error("Failed to load exercise database, falling back to sample data")
            rag_system.add_sample_data()  # Fallback to sample data

    except Exception as e:
        logger.error(f"Error loading exercise database: {e}")
        logger.info("Falling back to sample data...")
        rag_system.add_sample_data()  # Fallback to sample data

    # Initialize agent orchestrator
    logger.info("Setting up agent system...")
    orchestrator = AgentOrchestrator(rag_system)

    logger.info("System initialization completed!")
# Pydantic models for API requests/responses
class ChatRequest(BaseModel):
    user_id: str
    message: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    message: str
    agents_consulted: List[str]
    message_type: str
    follow_up_suggestions: List[str]
    session_id: Optional[str] = None

class WorkoutRequest(BaseModel):
    user_id: str
    duration_minutes: int
    body_parts: List[str]
    equipment: List[str]
    difficulty: Optional[str] = "beginner"
class DailyWorkoutRequest(BaseModel):
    user_id: str
    message: str

class WorkoutResponse(BaseModel):
    exercises: List[Dict[str, Any]]
    total_duration: int
    difficulty_level: str

class UserProfile(BaseModel):
    user_id: str
    goal: str
    experience: str
    equipment: List[str]
    restrictions: List[str]

# API Endpoints
@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "AI Fitness Coach API", "status": "running"}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "components": {
            "rag_system": "online" if rag_system else "offline",
            "orchestrator": "online" if orchestrator else "offline"
        }
    }


@app.get("/system/status")
async def system_status():
    """Get AI system status and training information"""
    from models.llm_interface import get_llm

    llm = get_llm()
    status = await llm.get_system_status()

    return {
        "system_name": "AI Fitness Coach - Multi-Agent System",
        "version": "1.0.0",
        "status": "production_ready",
        **status,
        "components": {
            "rag_system": "online" if rag_system else "offline",
            "agents": ["CoachAgent", "TrainerAgent", "MemoryAgent", "ResearchAgent"],
            "orchestrator": "online" if orchestrator else "offline"
        }
    }
@app.post("/auth/demo-token")
async def demo_token():
    """Get demo token for testing (remove in production)"""
    return await get_demo_token()

@app.get("/auth/verify")
async def verify_auth(current_user: str = Depends(verify_token)):
    """Verify authentication token"""
    return {"user_id": current_user, "status": "authenticated"}


@app.post("/chat", response_model=ChatResponse)
async def chat_with_coach(request: ChatRequest, current_user: str = Depends(verify_token)):
    """Main chat endpoint for fitness coaching (requires authentication)"""
    try:
        if not orchestrator:
            raise AppError("System not ready", 503, "SYSTEM_NOT_READY")

        # Validate inputs
        validated_user_id = validate_user_id(request.user_id)
        validated_message = validate_user_input(request.message)

        # Check if authenticated user matches request
        if validated_user_id != current_user:
            raise AppError("Access denied", 403, "ACCESS_DENIED")

        # Check rate limiting
        check_rate_limit(current_user)

        # Process message through orchestrator
        response = await orchestrator.process_message(
            validated_user_id,
            validated_message
        )

        # Store conversation in RAG system
        rag_system.add_conversation(
            validated_user_id,
            validated_message,
            response['message']
        )

        return ChatResponse(
            message=response['message'],
            agents_consulted=response['agents_consulted'],
            message_type=response['message_type'],
            follow_up_suggestions=response['follow_up_suggestions'],
            session_id=request.session_id
        )

    except AppError:
        raise
    except Exception as e:
        logger.error(f"Chat processing error: {e}")
        raise AppError("Error processing chat message", 500, "CHAT_PROCESSING_ERROR")

@app.post("/workout-recommendation", response_model=WorkoutResponse)
async def recommend_workout(request: WorkoutRequest):
    """Generate personalized workout recommendations"""
    try:
        if not rag_system:
            raise HTTPException(status_code=503, detail="System not ready")

        # Search for relevant exercises
        search_query = f"{' '.join(request.body_parts)} {request.difficulty} {' '.join(request.equipment)}"
        exercises = rag_system.search_exercises(search_query, max_results=5)

        # Format exercises for response
        formatted_exercises = []
        for exercise in exercises:
            formatted_exercises.append({
                'name': exercise['metadata']['name'],
                'muscle_groups': exercise['metadata']['muscle_groups'].split(', '),
                'instructions': exercise['metadata']['instructions'],
                'form_cues': exercise['metadata']['form_cues'],
                'equipment': exercise['metadata']['equipment'].split(', '),
                'difficulty': exercise['metadata']['difficulty']
            })

        return WorkoutResponse(
            exercises=formatted_exercises,
            total_duration=request.duration_minutes,
            difficulty_level=request.difficulty
        )

    except Exception as e:
        logger.error(f"Workout recommendation error: {e}")
        raise HTTPException(status_code=500, detail="Error generating workout plan")

@app.get("/user/{user_id}/profile", response_model=UserProfile)
async def get_user_profile(user_id: str):
    """Get user profile information"""
    try:
        if not rag_system:
            raise HTTPException(status_code=503, detail="System not ready")
        
        profile_data = rag_system.user_db.get_user_profile(user_id)
        return UserProfile(**profile_data)
        
    except Exception as e:
        logger.error(f"Profile retrieval error: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving user profile")

@app.put("/user/{user_id}/profile")
async def update_user_profile(user_id: str, profile: UserProfile):
    """Update user profile information"""
    try:
        if not rag_system:
            raise HTTPException(status_code=503, detail="System not ready")
        
        rag_system.user_db.update_user_profile(user_id, profile.dict())
        return {"message": "Profile updated successfully"}
        
    except Exception as e:
        logger.error(f"Profile update error: {e}")
        raise HTTPException(status_code=500, detail="Error updating user profile")

@app.get("/exercises/search")
async def search_exercises(query: str, limit: int = 5):
    """Search for exercises"""
    try:
        if not rag_system:
            raise HTTPException(status_code=503, detail="System not ready")
        
        exercises = rag_system.search_exercises(query, max_results=limit)
        
        # Format for response
        formatted_exercises = []
        for exercise in exercises:
            formatted_exercises.append({
                'name': exercise['metadata']['name'],
                'muscle_groups': exercise['metadata']['muscle_groups'],
                'instructions': exercise['metadata']['instructions'],
                'relevance_score': exercise['relevance_score']
            })
        
        return {"exercises": formatted_exercises}
        
    except Exception as e:
        logger.error(f"Exercise search error: {e}")
        raise HTTPException(status_code=500, detail="Error searching exercises")

@app.get("/nutrition/search")
async def search_nutrition(query: str, limit: int = 3):
    """Search for nutrition information"""
    try:
        if not rag_system:
            raise HTTPException(status_code=503, detail="System not ready")
        
        nutrition = rag_system.search_nutrition(query, max_results=limit)
        
        # Format for response
        formatted_nutrition = []
        for item in nutrition:
            formatted_nutrition.append({
                'name': item['metadata']['name'],
                'content': item['metadata']['content'],
                'category': item['metadata']['category'],
                'relevance_score': item['relevance_score']
            })
        
        return {"nutrition_info": formatted_nutrition}
        
    except Exception as e:
        logger.error(f"Nutrition search error: {e}")
        raise HTTPException(status_code=500, detail="Error searching nutrition data")


@app.post("/generate-daily-workout")
async def generate_daily_workout(
        request: DailyWorkoutRequest,
        current_user: str = Depends(verify_token)
):
    """Generate personalized daily workout with research and memory context"""
    try:
        user_id = validate_user_id(request.user_id)
        message = validate_user_input(request.message, max_length=5000)

        logger.info(f"Generating workout for user: {user_id}")

        # Get memory context and research
        from agents.core import MemoryAgent, ResearchAgent

        memory_agent = MemoryAgent(rag_system)
        research_agent = ResearchAgent()

        # Get user context
        memory_input = {'user_id': user_id, 'message': message}
        memory_result = await memory_agent.process(memory_input)

        # Get research data
        research_input = {'user_id': user_id, 'message': message}
        research_result = await research_agent.process(research_input)

        # Build enhanced context
        user_profile = memory_result['user_context']['profile']
        engagement_level = memory_result['user_context']['engagement_level']
        common_topics = memory_result['user_context'].get('common_topics', [])

        # Build research context if available
        research_context = ""
        if research_result['type'] == 'research_enhanced':
            research_context = "\n\nRecent research findings:\n"
            for result in research_result.get('sources', [])[:2]:
                research_context += f"- {result}\n"

        # Enhanced workout generation prompt
        workout_prompt = f"""Generate a personalized workout plan for this user.

User Request: {message}

User Profile:
- Experience Level: {user_profile.get('experience', 'beginner')}
- Goal: {user_profile.get('goal', 'general_fitness')}
- Engagement: {engagement_level}
- Interests: {', '.join(common_topics) if common_topics else 'general fitness'}

{research_context}

Create a specific, actionable workout plan that:
1. Matches their current fitness level
2. Addresses their stated mood/energy level
3. Aligns with their goals
4. Includes specific exercises, sets, reps, and rest periods
5. Can be done in 30-45 minutes

Be specific and practical. Format as a clear workout routine."""

        # Generate workout using orchestrator
        response = await orchestrator.process_message(user_id, workout_prompt)

        return {
            "workout_plan": response['message'],
            "agents_consulted": response['agents_consulted'],
            "user_context": {
                "experience": user_profile.get('experience'),
                "goal": user_profile.get('goal'),
                "engagement": engagement_level
            }
        }

    except AppError as e:
        raise e
    except Exception as e:
        logger.error(f"Workout generation error: {str(e)}")
        raise AppError("Failed to generate workout plan", 500)
# Demo endpoint for testing
@app.get("/demo")
async def demo_endpoint():
    """Demo endpoint to test the system"""
    return {
        "message": "AI Fitness Coach Demo",
        "available_endpoints": [
            "POST /chat - Chat with AI coach",
            "POST /workout-recommendation - Get workout plans",
            "GET /user/{user_id}/profile - Get user profile",
            "GET /exercises/search?query=... - Search exercises",
            "GET /nutrition/search?query=... - Search nutrition info"
        ],
        "sample_requests": {
            "chat": {
                "user_id": "demo_user",
                "message": "I'm new to fitness and need help getting started"
            },
            "workout": {
                "user_id": "demo_user",
                "duration_minutes": 30,
                "body_parts": ["chest", "arms"],
                "equipment": ["bodyweight"],
                "difficulty": "beginner"
            }
        }
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=False,
        log_level="info"
    )
