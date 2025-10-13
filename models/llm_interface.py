import os
import asyncio
import httpx
import logging
from typing import Dict, Any, Optional
from openai import AsyncOpenAI

logger = logging.getLogger(__name__)


class OpenAIInterface:
    """Modern OpenAI interface using async client"""

    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")

        self.client = AsyncOpenAI(api_key=self.api_key)
        logger.info("OpenAI GPT-4 API initialized successfully")

    async def generate_response(self, prompt: str, agent_type: str = "general", context: Dict[str, Any] = None):
        """Generate response using OpenAI GPT-4 API"""
        try:
            system_messages = {
                "coach": """You are an empathetic and motivational fitness coach. Provide supportive, encouraging advice while being practical and safety-conscious. 

IMPORTANT CONTEXT:
- Our team has collected 2,078 real fitness conversations from Reddit, YouTube, and fitness websites
- We're currently training a custom AI model on this data (70% nutrition, 30% exercise focused)
- The custom model is being improved with better architecture
- For now, you're powered by GPT-4 to ensure the best quality responses

Keep responses concise (2-3 paragraphs), actionable, and focus on sustainable fitness habits.""",

                "trainer": """You are a professional personal trainer with expertise in exercise form, programming, and safety. Provide specific, technical guidance while prioritizing proper form and injury prevention.

IMPORTANT CONTEXT:
- Our team has collected 2,078 real fitness conversations including detailed exercise instructions
- We're training a custom fitness AI model on this comprehensive dataset
- Currently using GPT-4 for production-quality responses while our custom model is being improved

Focus on proper form, progressive overload, and injury prevention. Keep responses practical and specific.""",

                "nutrition": """You are a qualified nutrition expert. Provide evidence-based nutritional advice while emphasizing balanced approaches and avoiding extreme recommendations.

IMPORTANT CONTEXT:
- Our dataset includes 1,469 nutrition-focused conversations (70% of our 2,078 samples)
- We're training a custom nutrition AI model on real community discussions
- Using GPT-4 currently while improving our custom model architecture

Provide balanced, sustainable nutrition advice. Avoid extreme diets or unsustainable restrictions.""",

                "memory": "You are a fitness memory specialist who tracks user progress, preferences, and workout history to provide personalized recommendations.",

                "research": "You are a fitness research specialist who provides evidence-based insights on the latest fitness trends, studies, and best practices.",

                "general": """You are an AI fitness coach with expertise in exercise, nutrition, and wellness. Provide helpful, safe, and encouraging fitness guidance.

IMPORTANT CONTEXT:
- Powered by GPT-4 for production-quality responses
- Our team has collected 2,078 real fitness conversations for training a custom model
- The custom model is being improved and will be integrated when ready
- Dataset includes 70% nutrition and 30% exercise content from authentic sources

Provide evidence-based, sustainable fitness advice. Prioritize user safety and long-term adherence."""
            }

            system_message = system_messages.get(agent_type, system_messages["general"])

            # Add context if provided
            context_str = ""
            if context:
                user_level = context.get('experience', 'beginner')
                equipment = context.get('equipment', ['bodyweight'])
                context_str = f"\n\nUser context: {user_level} level, available equipment: {', '.join(equipment)}"

            full_prompt = prompt + context_str

            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": full_prompt}
                ],
                max_tokens=250,  # Slightly increased for detailed responses
                temperature=0.7,
                top_p=0.9
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return "I'm having trouble connecting right now, but I'm here to help with your fitness journey. Please try again in a moment."


class CustomModelInterface:
    """Interface for custom trained fitness model (currently disabled)"""

    def __init__(self, model_url: str = "http://localhost:8001"):
        self.model_url = model_url
        self.timeout = 30.0
        self.enabled = False  # DISABLED until model is retrained

    async def generate_response(self, prompt: str, max_length: int = 150):
        """Generate response using custom model (currently disabled)"""
        if not self.enabled:
            raise Exception("Custom model disabled - using GPT-4")

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.model_url}/chat",
                    json={
                        "message": prompt,
                        "max_length": max_length,
                        "temperature": 0.7
                    }
                )

                if response.status_code == 200:
                    result = response.json()
                    return result["response"]
                else:
                    raise Exception(f"HTTP {response.status_code}")

        except Exception as e:
            raise Exception(f"Custom model error: {str(e)}")

    async def health_check(self) -> bool:
        """Check if custom model is available"""
        if not self.enabled:
            return False
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.model_url}/health")
                return response.status_code == 200
        except:
            return False


class HybridLLMInterface:
    """Production LLM interface using GPT-4"""

    def __init__(self):
        self.openai_interface = OpenAIInterface()
        self.custom_interface = CustomModelInterface()
        self.use_gpt4 = True  # ALWAYS use GPT-4 for now
        logger.info("Production LLM: GPT-4 (Custom model in development)")

    async def generate_response(self, prompt: str, agent_type: str = "general", context: Dict[str, Any] = None):
        """Generate response using GPT-4 (production ready)"""

        # ALWAYS use GPT-4 for production quality
        try:
            response = await self.openai_interface.generate_response(prompt, agent_type, context)
            logger.info("Response generated by GPT-4")
            return response
        except Exception as e:
            logger.error(f"GPT-4 error: {e}")
            return "I apologize, but I'm having trouble generating a response right now. Please try again in a moment."

    async def get_system_status(self) -> Dict[str, Any]:
        """Get current system status"""
        return {
            "current_model": "GPT-4",
            "custom_model_status": "in_development",
            "dataset_collected": True,
            "dataset_size": 2078,
            "dataset_composition": {
                "nutrition": "70% (1,469 samples)",
                "exercise": "30% (609 samples)"
            },
            "data_sources": [
                "Reddit fitness communities",
                "YouTube fitness channels",
                "Professional fitness websites"
            ],
            "next_steps": "Training custom model with improved architecture (Llama/Qwen)",
            "production_ready": True
        }


# Global interface instance
_llm_interface = None


def get_llm():
    """Get the production LLM interface instance"""
    global _llm_interface
    if _llm_interface is None:
        _llm_interface = HybridLLMInterface()
    return _llm_interface


# Backward compatibility classes
class ChatGPTInterface:
    """Legacy interface for backward compatibility"""

    def __init__(self):
        self.interface = get_llm()

    def generate_response(self, prompt: str, context: Dict[str, Any], max_tokens: int = 200,
                          agent_type: str = "general"):
        """Sync wrapper for legacy code"""
        return asyncio.run(self.interface.generate_response(prompt, agent_type, context))


class LLMInterface:
    """Legacy interface for backward compatibility"""

    def __init__(self):
        self.interface = get_llm()

    def generate_response(self, prompt: str, context: Dict[str, Any] = None, max_tokens: int = 200):
        """Sync wrapper for legacy code"""
        return asyncio.run(self.interface.generate_response(prompt, "general", context))