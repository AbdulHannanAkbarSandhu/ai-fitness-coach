# rag_system/core.py - Core RAG system implementation
import chromadb
from chromadb.config import Settings
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any, Optional
import json
import sqlite3
from datetime import datetime, timedelta
import os
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FitnessRAGSystem:
    """Complete RAG system for fitness coaching"""
    
    def __init__(self, persist_directory: str = "./chroma_db"):
        logger.info("Initializing RAG System...")
        
        # Initialize embedding model
        logger.info("Loading embedding model...")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Initialize Chroma client
        logger.info("Setting up vector database...")
        self.chroma_client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Create collections for different data types
        self.collections = self.setup_collections()
        
        # Initialize user database
        self.user_db = UserDatabase()
        
        logger.info("RAG System initialized successfully!")
        
    def setup_collections(self) -> Dict:
        """Create separate collections for different data types"""
        collections = {}
        
        # Exercise database collection
        collections['exercises'] = self.chroma_client.get_or_create_collection(
            name="exercise_database",
            metadata={"description": "Exercise instructions, form cues, and variations"}
        )
        
        # Nutrition knowledge collection
        collections['nutrition'] = self.chroma_client.get_or_create_collection(
            name="nutrition_knowledge",
            metadata={"description": "Nutrition facts, meal planning, and dietary guidance"}
        )
        
        # User conversations collection
        collections['conversations'] = self.chroma_client.get_or_create_collection(
            name="user_conversations",
            metadata={"description": "User chat history and context"}
        )
        
        return collections
    
    def add_sample_data(self):
        """Add some sample fitness data to get started"""
        logger.info("Adding sample fitness data...")
        
        # Sample exercises
        sample_exercises = [
            {
                'name': 'Push-ups',
                'muscle_groups': ['chest', 'arms', 'core'],
                'equipment': ['bodyweight'],
                'difficulty': 'beginner',
                'instructions': 'Start in plank position, lower chest to ground, push back up',
                'form_cues': 'Keep body straight, engage core, full range of motion',
                'common_mistakes': 'Sagging hips, partial range of motion, flared elbows'
            },
            {
                'name': 'Squats',
                'muscle_groups': ['legs', 'glutes', 'core'],
                'equipment': ['bodyweight'],
                'difficulty': 'beginner',
                'instructions': 'Stand with feet shoulder-width apart, lower hips back and down, stand up',
                'form_cues': 'Chest up, knees track over toes, weight in heels',
                'common_mistakes': 'Knees cave in, forward lean, shallow depth'
            },
            {
                'name': 'Plank',
                'muscle_groups': ['core', 'shoulders'],
                'equipment': ['bodyweight'],
                'difficulty': 'beginner',
                'instructions': 'Hold push-up position with straight body from head to heels',
                'form_cues': 'Engage core, neutral spine, breathe normally',
                'common_mistakes': 'Sagging hips, raised hips, holding breath'
            }
        ]
        
        # Add exercises to vector database
        for i, exercise in enumerate(sample_exercises):
            document_text = f"""
Exercise: {exercise['name']}
Muscle Groups: {', '.join(exercise['muscle_groups'])}
Equipment: {', '.join(exercise['equipment'])}
Difficulty: {exercise['difficulty']}
Instructions: {exercise['instructions']}
Form Cues: {exercise['form_cues']}
Common Mistakes: {exercise['common_mistakes']}
"""
            
            self.collections['exercises'].add(
                documents=[document_text],
                metadatas=[{
                    'name': exercise['name'],
                    'muscle_groups': ', '.join(exercise['muscle_groups']),
                    'equipment': ', '.join(exercise['equipment']),
                    'difficulty': exercise['difficulty'],
                    'instructions': exercise['instructions'],
                    'form_cues': exercise['form_cues'],
                    'common_mistakes': exercise['common_mistakes']
                }],
                ids=[f"exercise_{i}"]
            )
        
        # Sample nutrition data
        sample_nutrition = [
            {
                'name': 'Protein for Muscle Building',
                'content': 'Aim for 0.8-1g protein per pound of body weight. Good sources include chicken, fish, eggs, beans, and Greek yogurt.',
                'category': 'macronutrients'
            },
            {
                'name': 'Pre-workout Nutrition',
                'content': 'Eat a light snack 30-60 minutes before exercising. Include carbs for energy and avoid high fat/fiber foods.',
                'category': 'meal_timing'
            }
        ]
        
        for i, nutrition in enumerate(sample_nutrition):
            document_text = f"""
Topic: {nutrition['name']}
Content: {nutrition['content']}
Category: {nutrition['category']}
"""
            
            self.collections['nutrition'].add(
                documents=[document_text],
                metadatas=[{
                    'name': nutrition['name'],
                    'content': nutrition['content'],
                    'category': nutrition['category']
                }],
                ids=[f"nutrition_{i}"]
            )
        
        logger.info("Sample data added successfully!")
    
    def search_exercises(self, query: str, max_results: int = 5) -> List[Dict]:
        """Search for relevant exercises"""
        try:
            results = self.collections['exercises'].query(
                query_texts=[query],
                n_results=max_results,
                include=['documents', 'metadatas', 'distances']
            )
            
            exercise_results = []
            for i, doc in enumerate(results['documents'][0]):
                exercise_results.append({
                    'document': doc,
                    'metadata': results['metadatas'][0][i],
                    'relevance_score': 1.0 - results['distances'][0][i]
                })
            
            return exercise_results
            
        except Exception as e:
            logger.error(f"Exercise search failed: {e}")
            return []
    
    def search_nutrition(self, query: str, max_results: int = 3) -> List[Dict]:
        """Search for nutrition information"""
        try:
            results = self.collections['nutrition'].query(
                query_texts=[query],
                n_results=max_results,
                include=['documents', 'metadatas', 'distances']
            )
            
            nutrition_results = []
            for i, doc in enumerate(results['documents'][0]):
                nutrition_results.append({
                    'document': doc,
                    'metadata': results['metadatas'][0][i],
                    'relevance_score': 1.0 - results['distances'][0][i]
                })
            
            return nutrition_results
            
        except Exception as e:
            logger.error(f"Nutrition search failed: {e}")
            return []
    
    def add_conversation(self, user_id: str, message: str, response: str):
        """Store user conversation for context"""
        conversation_text = f"""
User: {message}
Assistant: {response}
Timestamp: {datetime.now().isoformat()}
"""
        
        conversation_id = f"conv_{user_id}_{datetime.now().timestamp()}"
        
        try:
            self.collections['conversations'].add(
                documents=[conversation_text],
                metadatas=[{
                    'user_id': user_id,
                    'timestamp': datetime.now().isoformat()
                }],
                ids=[conversation_id]
            )
        except Exception as e:
            logger.error(f"Failed to store conversation: {e}")

class UserDatabase:
    """Simple user database using SQLite"""
    
    def __init__(self, db_path: str = "users.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_profiles (
                user_id TEXT PRIMARY KEY,
                goal TEXT,
                experience TEXT,
                equipment TEXT,
                restrictions TEXT,
                created_date TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def get_user_profile(self, user_id: str) -> Dict:
        """Get user profile"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM user_profiles WHERE user_id = ?', (user_id,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'user_id': result[0],
                'goal': result[1],
                'experience': result[2],
                'equipment': json.loads(result[3]) if result[3] else [],
                'restrictions': json.loads(result[4]) if result[4] else [],
                'created_date': result[5]
            }
        else:
            # Create default profile
            default_profile = {
                'user_id': user_id,
                'goal': 'general_fitness',
                'experience': 'beginner',
                'equipment': ['bodyweight'],
                'restrictions': [],
                'created_date': datetime.now().isoformat()
            }
            self.update_user_profile(user_id, default_profile)
            return default_profile
    
    def update_user_profile(self, user_id: str, profile_data: Dict):
        """Update user profile"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO user_profiles 
            (user_id, goal, experience, equipment, restrictions, created_date)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            user_id,
            profile_data.get('goal'),
            profile_data.get('experience'),
            json.dumps(profile_data.get('equipment', [])),
            json.dumps(profile_data.get('restrictions', [])),
            profile_data.get('created_date', datetime.now().isoformat())
        ))
        
        conn.commit()
        conn.close()

# Test function
def test_rag_system():
    """Test the RAG system"""
    print("Testing RAG System...")
    
    rag = FitnessRAGSystem()
    #rag.add_sample_data()
    
    # Test exercise search
    print("\n=== Testing Exercise Search ===")
    exercises = rag.search_exercises("chest workout bodyweight")
    for exercise in exercises:
        print(f"Exercise: {exercise['metadata']['name']}")
        print(f"Relevance: {exercise['relevance_score']:.2f}")
        print()
    
    # Test nutrition search
    print("\n=== Testing Nutrition Search ===")
    nutrition = rag.search_nutrition("protein muscle building")
    for item in nutrition:
        print(f"Topic: {item['metadata']['name']}")
        print(f"Relevance: {item['relevance_score']:.2f}")
        print()
    
    # Test user database
    print("\n=== Testing User Database ===")
    profile = rag.user_db.get_user_profile("test_user")
    print(f"User Profile: {profile}")
    
    print("\nRAG System test completed!")

if __name__ == "__main__":
    test_rag_system()
