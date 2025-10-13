# agents/core.py - Multi-agent system for fitness coaching
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
import asyncio
import os

logger = logging.getLogger(__name__)
WORKOUT_SESSION_KEYWORDS = [
    'workout session mode',
    'start this workout',
    'guide me through',
    'walk me through',
    'do this exact workout',
    'follow this plan'
]

class BaseAgent:
    """Base class for all fitness coaching agents"""

    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Main processing method for agent"""
        raise NotImplementedError


class CoachAgent(BaseAgent):
    """Mental health and motivational coaching agent"""

    def __init__(self):
        super().__init__(
            name="Coach",
            description="Empathetic fitness and mental health coach"
        )

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        message = input_data.get('message', '')
        user_context = input_data.get('user_context', {})

        # Generate coaching response using LLM
        response = await self.generate_coaching_response(message, user_context)

        return {
            'agent': self.name,
            'response': response,
            'type': 'coaching',
            'empathy_level': 'high'
        }

    async def generate_coaching_response(self, message: str, context: Dict) -> str:
        """Generate empathetic coaching response using hybrid LLM"""
        from models.llm_interface import get_llm

        llm = get_llm()

        prompt = f"""User message: {message}

Please provide an empathetic, supportive response as a fitness coach. Consider:
- User's experience level and goals
- Motivation and encouragement
- Practical next steps
- Building confidence and consistency"""

        return await llm.generate_response(prompt, "coach", context)


class TrainerAgent(BaseAgent):
    """Exercise programming and form coaching agent"""

    def __init__(self, rag_system):
        super().__init__(
            name="Trainer",
            description="Exercise programming and form specialist"
        )
        self.rag_system = rag_system

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        message = input_data.get('message', '')
        user_context = input_data.get('user_context', {})

        # Check if this is a workout session
        is_workout_session = self._is_workout_session(message)

        # Search for relevant exercises
        exercises = self.rag_system.search_exercises(message, max_results=3)

        # Generate training response
        if is_workout_session:
            response = await self.generate_workout_session_response(message, user_context, exercises)
        else:
            response = await self.generate_training_response(message, user_context, exercises)

        return {
            'agent': self.name,
            'response': response,
            'type': 'workout_session' if is_workout_session else 'training',
            'exercises_recommended': [ex['metadata']['name'] for ex in exercises] if exercises else []
        }

    def _is_workout_session(self, message: str) -> bool:
        """Detect if this is a workout session request"""
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in WORKOUT_SESSION_KEYWORDS)

    async def generate_workout_session_response(self, message: str, context: Dict, exercises: List) -> str:
        """Generate step-by-step workout session guidance"""
        from models.llm_interface import get_llm

        llm = get_llm()

        # Extract exercise info if available
        exercise_info = ""
        if exercises:
            exercise_info = "\n\nExercise database information:\n"
            for ex in exercises[:3]:
                metadata = ex['metadata']
                name = metadata.get('name', 'Unknown Exercise')
                instructions = metadata.get('instructions', 'No instructions available')
                difficulty = metadata.get('difficulty', 'unknown')

                exercise_info += f"- {name} ({difficulty}): {instructions}\n"

        prompt = f"""You are a personal trainer conducting a LIVE workout session. The user has provided their workout plan in this message:

{message}

{exercise_info}

YOUR ROLE:
- Guide them through the FIRST exercise ONLY
- Be directive and specific
- Use this exact format:

**Exercise 1: [Name]**

Form Cues:
- [Point 1]
- [Point 2]
- [Point 3]

Sets & Reps: [X sets of Y reps]
Rest: [X seconds between sets]

After you complete this exercise, tell me when you're ready for the next one!

DO NOT:
- Discuss multiple exercises at once
- Give general advice
- Suggest alternatives unless asked

Be motivating but focused. Act like a drill sergeant who cares."""

        return await llm.generate_response(prompt, "trainer", context)

    async def generate_training_response(self, message: str, context: Dict, exercises: List) -> str:
        """Generate training response using hybrid LLM with exercise data"""
        from models.llm_interface import get_llm

        llm = get_llm()

        # Include exercise information in prompt
        exercise_info = ""
        if exercises:
            exercise_info = "\n\nRelevant exercises available:\n"
            for ex in exercises[:3]:
                metadata = ex['metadata']
                name = metadata.get('name', 'Unknown Exercise')
                instructions = metadata.get('instructions', 'No instructions available')
                difficulty = metadata.get('difficulty', 'unknown')
                equipment = metadata.get('equipment', 'unknown')

                exercise_info += f"- {name} ({difficulty}): {instructions[:100]}...\n"
                exercise_info += f"  Equipment: {equipment}\n\n"

        prompt = f"""User message: {message}

{exercise_info}

As a personal trainer, provide specific exercise guidance including:
- Proper form and technique
- Safety considerations
- Progression recommendations
- Equipment alternatives if needed"""

        return await llm.generate_response(prompt, "trainer", context)

class MemoryAgent(BaseAgent):
    """User context and progress tracking specialist"""

    def __init__(self, rag_system):
        super().__init__(
            name="Memory",
            description="User context and progress tracking specialist"
        )
        self.rag_system = rag_system

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        user_id = input_data.get('user_id')
        message = input_data.get('message', '')

        # Analyze user context and history
        context_analysis = self.analyze_user_context(user_id)
        progress_insights = self.analyze_progress_patterns(user_id)

        return {
            'agent': self.name,
            'user_context': context_analysis,
            'progress_insights': progress_insights,
            'type': 'memory_analysis',
            'recommendations': self.generate_context_recommendations(context_analysis, progress_insights)
        }

    def analyze_user_context(self, user_id: str) -> Dict[str, Any]:
        """Analyze comprehensive user context"""
        profile = self.rag_system.user_db.get_user_profile(user_id)

        # Get recent conversation history
        recent_conversations = self.get_recent_conversations(user_id, days=7)

        return {
            'profile': profile,
            'conversation_patterns': self.analyze_conversation_patterns(recent_conversations),
            'engagement_level': self.calculate_engagement_level(recent_conversations),
            'common_topics': self.extract_common_topics(recent_conversations)
        }

    def get_recent_conversations(self, user_id: str, days: int = 7) -> List[Dict]:
        """Retrieve recent conversations for analysis"""
        try:
            results = self.rag_system.collections['conversations'].query(
                query_texts=[f"user_id:{user_id}"],
                n_results=10,
                include=['documents', 'metadatas']
            )

            conversations = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    metadata = results['metadatas'][0][i]
                    if metadata.get('user_id') == user_id:
                        conversations.append({
                            'document': doc,
                            'metadata': metadata
                        })

            return conversations
        except Exception as e:
            logger.error(f"Error retrieving conversations: {e}")
            return []

    def analyze_conversation_patterns(self, conversations: List[Dict]) -> Dict[str, Any]:
        """Analyze patterns in user conversations"""
        if not conversations:
            return {'pattern': 'new_user', 'topics': [], 'frequency': 0}

        topics = []
        for conv in conversations:
            content = conv['document'].lower()
            if 'exercise' in content or 'workout' in content:
                topics.append('exercise_focused')
            elif 'motivated' in content or 'discouraged' in content:
                topics.append('motivation_seeking')
            elif 'nutrition' in content or 'diet' in content:
                topics.append('nutrition_interested')

        from collections import Counter
        topic_counts = Counter(topics)

        return {
            'primary_focus': topic_counts.most_common(1)[0][0] if topic_counts else 'exploring',
            'topic_diversity': len(set(topics)),
            'conversation_frequency': len(conversations)
        }

    def calculate_engagement_level(self, conversations: List[Dict]) -> str:
        """Calculate user engagement level"""
        conv_count = len(conversations)

        if conv_count >= 10:
            return 'highly_engaged'
        elif conv_count >= 5:
            return 'moderately_engaged'
        elif conv_count >= 2:
            return 'newly_engaged'
        else:
            return 'exploring'

    def extract_common_topics(self, conversations: List[Dict]) -> List[str]:
        """Extract common topics from conversations"""
        topics = []
        topic_keywords = {
            'strength_training': ['strength', 'lifting', 'weights', 'muscle'],
            'cardio': ['cardio', 'running', 'cycling', 'endurance'],
            'flexibility': ['stretch', 'flexibility', 'yoga', 'mobility'],
            'nutrition': ['nutrition', 'diet', 'eating', 'calories'],
            'motivation': ['motivation', 'discouraged', 'stuck', 'progress']
        }

        for conv in conversations:
            content = conv['document'].lower()
            for topic, keywords in topic_keywords.items():
                if any(keyword in content for keyword in keywords):
                    topics.append(topic)

        from collections import Counter
        topic_counts = Counter(topics)
        return [topic for topic, count in topic_counts.most_common(3)]

    def analyze_progress_patterns(self, user_id: str) -> Dict[str, Any]:
        """Analyze user progress and patterns"""
        profile = self.rag_system.user_db.get_user_profile(user_id)

        days_since_creation = self.calculate_days_since_creation(profile.get('created_date'))

        return {
            'days_active': days_since_creation,
            'consistency_trend': 'establishing' if days_since_creation < 14 else 'developing',
            'goal_alignment': self.assess_goal_alignment(profile),
            'suggested_adjustments': self.suggest_goal_adjustments(profile, days_since_creation)
        }

    def calculate_days_since_creation(self, created_date: str) -> int:
        """Calculate days since profile creation"""
        try:
            from datetime import datetime
            created = datetime.fromisoformat(created_date.replace('Z', '+00:00'))
            now = datetime.now()
            return (now - created).days
        except:
            return 0

    def assess_goal_alignment(self, profile: Dict) -> str:
        """Assess if user activities align with stated goals"""
        goal = profile.get('goal', 'general_fitness')
        experience = profile.get('experience', 'beginner')

        if goal == 'weight_loss' and experience == 'beginner':
            return 'appropriate_start'
        elif goal == 'muscle_building' and experience == 'advanced':
            return 'well_aligned'
        else:
            return 'developing_alignment'

    def suggest_goal_adjustments(self, profile: Dict, days_active: int) -> List[str]:
        """Suggest goal adjustments based on progress"""
        suggestions = []
        goal = profile.get('goal', 'general_fitness')

        if days_active < 7:
            suggestions.append("Focus on consistency - aim for 3 workouts this week")
        elif days_active < 30:
            suggestions.append("Consider tracking your workouts to monitor progress")
        else:
            suggestions.append("Ready to increase workout intensity or duration")

        return suggestions

    def generate_context_recommendations(self, context: Dict, progress: Dict) -> List[str]:
        """Generate contextual recommendations"""
        recommendations = []

        engagement = context.get('engagement_level', 'exploring')

        if engagement == 'newly_engaged':
            recommendations.append("Build workout consistency with 2-3 sessions per week")
        elif engagement == 'highly_engaged':
            recommendations.append("Consider setting progressive goals and tracking metrics")

        return recommendations


class ResearchAgent(BaseAgent):
    """Web search and information retrieval specialist"""

    def __init__(self):
        super().__init__(
            name="Research",
            description="Web search and latest information specialist"
        )

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        message = input_data.get('message', '')

        # Detect if research is needed
        research_query = self.extract_research_query(message)

        if research_query:
            research_results = await self.search_fitness_information(research_query)
            return {
                'agent': self.name,
                'response': self.synthesize_research(research_results, message),
                'type': 'research_enhanced',
                'sources': research_results.get('sources', [])
            }

        return {
            'agent': self.name,
            'response': "",
            'type': 'no_research_needed'
        }

    def extract_research_query(self, message: str) -> str:
        """Extract research query from user message - prioritize scientific sources"""
        research_indicators = [
            'latest', 'current', 'recent', 'new', 'trending',
            'best practices', '2024', '2025', 'studies show',
            'research shows', 'what does science say', 'science',
            'evidence'
        ]

        message_lower = message.lower()
        if any(indicator in message_lower for indicator in research_indicators):
            # Add "pubmed OR journal OR study" to get scientific results
            if 'exercise' in message_lower or 'workout' in message_lower:
                return "exercise training science pubmed journal 2024"
            elif 'nutrition' in message_lower or 'diet' in message_lower:
                return "nutrition protein diet science journal 2024"
            elif 'supplement' in message_lower:
                return "supplement efficacy clinical trial study 2024"
            elif 'cardio' in message_lower or 'running' in message_lower:
                return "cardiovascular training science study 2024"
            elif 'strength' in message_lower or 'muscle' in message_lower:
                return "resistance training muscle hypertrophy study 2024"
            else:
                return "exercise physiology training science journal 2024"

        return ""

    async def search_fitness_information(self, query: str) -> Dict[str, Any]:
        """Real web search using SerpAPI - prioritize scientific sources"""
        import os

        try:
            from serpapi import GoogleSearch

            api_key = os.getenv("SERPAPI_KEY")

            if not api_key:
                logger.warning("SERPAPI_KEY not found, using fallback research data")
                return self._get_fallback_research(query)

            params = {
                "q": query,
                "api_key": api_key,
                "num": 5,  # Get more results to filter
                "engine": "google"
            }

            search = GoogleSearch(params)
            results = search.get_dict()

            organic_results = results.get("organic_results", [])

            # Prioritize scientific/credible sources
            scientific_domains = [
                'pubmed', 'nih.gov', 'ncbi', 'springer', 'sciencedirect',
                'journals', 'acsm.org', 'exercise', 'physiology',
                'nutrition.org', 'nsca', 'acefitness'
            ]

            formatted_results = []

            # First pass: get scientific sources
            for result in organic_results:
                link = result.get('link', '').lower()
                if any(domain in link for domain in scientific_domains):
                    formatted_results.append({
                        'title': result.get('title', 'No title'),
                        'summary': result.get('snippet', 'No summary')[:250],
                        'source': result.get('displayed_link', result.get('link', 'Unknown source'))
                    })
                    if len(formatted_results) >= 2:
                        break

            # If not enough scientific sources, add credible general sources
            if len(formatted_results) < 2:
                for result in organic_results:
                    link = result.get('link', '').lower()
                    # Exclude clickbait domains
                    if not any(bad in link for bad in ['trends', 'fads', 'blog', 'listicle']):
                        formatted_results.append({
                            'title': result.get('title', 'No title'),
                            'summary': result.get('snippet', 'No summary')[:250],
                            'source': result.get('displayed_link', result.get('link', 'Unknown source'))
                        })
                        if len(formatted_results) >= 2:
                            break

            logger.info(f"SerpAPI: Found {len(formatted_results)} filtered results for '{query}'")

            if not formatted_results:
                logger.warning("No quality results from SerpAPI, using fallback")
                return self._get_fallback_research(query)

            return {
                'query': query,
                'results': formatted_results,
                'sources': [r['source'] for r in formatted_results]
            }

        except Exception as e:
            logger.error(f"SerpAPI error: {e}, using fallback research data")
            return self._get_fallback_research(query)
    def _get_fallback_research(self, query: str) -> Dict[str, Any]:
        """Fallback to curated research data if API fails"""
        fitness_research_db = {
            'latest fitness exercise trends 2024': {
                'results': [
                    {
                        'title': 'Zone 2 Training Gains Popularity in 2024',
                        'summary': 'Low-intensity cardio training (60-70% max heart rate) for metabolic health shows strong evidence in recent studies',
                        'source': 'Journal of Sports Science'
                    },
                    {
                        'title': 'Functional Movement Patterns Focus',
                        'summary': 'Movement quality over quantity emphasized in recent training protocols, focusing on multi-planar movements',
                        'source': 'American College of Sports Medicine'
                    }
                ]
            },
            'current nutrition research 2024': {
                'results': [
                    {
                        'title': 'Protein Distribution Throughout Day',
                        'summary': 'Spreading protein intake (20-40g per meal) across meals shows better muscle protein synthesis than single large doses',
                        'source': 'International Journal of Sport Nutrition'
                    },
                    {
                        'title': 'Micronutrient Timing for Athletes',
                        'summary': 'Strategic nutrient timing around workouts can optimize performance and recovery in trained athletes',
                        'source': 'Sports Medicine Review'
                    }
                ]
            },
            'supplement research evidence 2024': {
                'results': [
                    {
                        'title': 'Creatine Monohydrate Remains Gold Standard',
                        'summary': 'Extensive research continues to support creatine monohydrate (3-5g daily) for strength and power improvements',
                        'source': 'Journal of Sports Medicine'
                    },
                    {
                        'title': 'Vitamin D Deficiency in Athletes',
                        'summary': 'Many athletes show inadequate vitamin D levels (below 30 ng/mL) affecting performance and recovery',
                        'source': 'Sports Nutrition Society'
                    }
                ]
            },
            'fitness health trends 2024': {
                'results': [
                    {
                        'title': 'Personalized Training Programs Show Better Results',
                        'summary': 'Research indicates individualized programming based on genetics and recovery capacity outperforms generic plans',
                        'source': 'Sports Science Quarterly'
                    },
                    {
                        'title': 'Recovery Metrics Gain Importance',
                        'summary': 'Heart rate variability and sleep quality tracking help optimize training load and prevent overtraining',
                        'source': 'Exercise Physiology Review'
                    }
                ]
            }
        }

        research_data = fitness_research_db.get(query, {
            'results': [
                {
                    'title': 'Evidence-Based Fitness Approaches',
                    'summary': 'Current research emphasizes individualized, sustainable fitness programs based on scientific principles',
                    'source': 'Sports Science Quarterly'
                }
            ]
        })

        return {
            'query': query,
            'results': research_data['results'],
            'sources': [result['source'] for result in research_data['results']]
        }

    def synthesize_research(self, research_results: Dict, original_message: str) -> str:
        """Synthesize research results into concise, actionable insights"""
        results = research_results.get('results', [])

        if not results:
            return ""

        response = "**Latest Research Insights:**\n"

        for result in results[:2]:
            # Extract key finding from title and summary
            title = result['title']
            summary = result['summary'][:150]  # Shorter summaries
            source = result['source'].split('/')[0] if '/' in result['source'] else result['source']

            response += f"• {title}: {summary} ({source})\n"

        return response

# Simple orchestrator to coordinate agents
class AgentOrchestrator:
    """Coordinates multiple agents for comprehensive responses"""

    def __init__(self, rag_system):
        self.rag_system = rag_system
        self.coach = CoachAgent()
        self.trainer = TrainerAgent(rag_system)
        self.memory = MemoryAgent(rag_system)
        self.research = ResearchAgent()

    async def process_message(self, user_id: str, message: str) -> Dict[str, Any]:
        """Process message through appropriate agents with memory context and research"""

        # ALWAYS get user context from Memory Agent
        memory_input = {'user_id': user_id, 'message': message}
        memory_result = await self.memory.process(memory_input)

        # ALWAYS check if research is needed
        research_input = {'user_id': user_id, 'message': message}
        research_result = await self.research.process(research_input)

        # Enhanced input data with BOTH memory AND research
        input_data = {
            'user_id': user_id,
            'message': message,
            'user_context': memory_result['user_context']['profile'],
            'memory_insights': memory_result,
            'research_data': research_result if research_result['type'] == 'research_enhanced' else None
        }

        # Determine which agents to use
        message_type = self.classify_message(message)

        agents_used = []
        responses = []

        if message_type == 'workout_session':
            trainer_response = await self.trainer.process(input_data)
            responses.append(trainer_response)
            agents_used.append('Trainer')

        elif message_type == 'exercise_request':
            trainer_response = await self.trainer.process(input_data)
            responses.append(trainer_response)
            agents_used.append('Trainer')

        elif message_type == 'motivation_needed':
            coach_response = await self.coach.process(input_data)
            responses.append(coach_response)
            agents_used.append('Coach')

        else:  # General or mixed
            coach_response = await self.coach.process(input_data)
            trainer_response = await self.trainer.process(input_data)
            responses.extend([coach_response, trainer_response])
            agents_used.extend(['Coach', 'Trainer'])

        # ALWAYS add Memory and Research to consulted list
        agents_used.append('Memory')
        if research_result['type'] == 'research_enhanced':
            agents_used.append('Research')

        # Synthesize final response with research and memory
        final_response = self.synthesize_responses_with_research(
            responses, message_type, memory_result, research_result
        )

        return {
            'message': final_response,
            'agents_consulted': agents_used,
            'message_type': message_type,
            'follow_up_suggestions': self.generate_enhanced_follow_ups(message_type,
                                                                       memory_result) if message_type != 'workout_session' else []
        }

    def classify_message(self, message: str) -> str:
        """Classify message type for agent routing"""
        message_lower = message.lower()

        # Check for workout session FIRST (highest priority)
        if any(keyword in message_lower for keyword in WORKOUT_SESSION_KEYWORDS):
            return 'workout_session'

        # Check for motivation needs
        elif any(word in message_lower for word in
                 ['discouraged', 'unmotivated', 'stuck', 'frustrated', 'give up', 'plateau']):
            return 'motivation_needed'
        elif any(word in message_lower for word in ['exercise', 'workout', 'routine', 'training']):
            return 'exercise_request'
        elif any(word in message_lower for word in ['help', 'start', 'new', 'beginner']):
            return 'general'
        else:
            return 'general'

    def synthesize_responses_with_research(self, responses: List[Dict], message_type: str, memory_result: Dict,
                                           research_result: Dict) -> str:
        """Combine responses with memory context and research data"""
        if len(responses) == 1:
            base_response = responses[0]['response']
        else:
            # For multiple responses, prioritize based on message type
            if message_type == 'exercise_request':
                base_response = responses[0]['response'] if responses[0]['agent'] == 'Trainer' else responses[1][
                    'response']
            else:
                base_response = responses[0]['response']

        # Add research data if available
        if research_result['type'] == 'research_enhanced' and research_result['response']:
            base_response += f"\n\n{research_result['response']}"

        # Add memory insights if user has interaction history
        engagement = memory_result['user_context']['engagement_level']
        if engagement != 'exploring':
            recommendations = memory_result.get('recommendations', [])
            if recommendations:
                memory_note = f"\n\nBased on your history: {recommendations[0]}"
                base_response += memory_note

        return base_response

    def generate_follow_up_suggestions(self, message_type: str, user_context: Dict) -> List[str]:
        """Generate contextual follow-up suggestions"""
        suggestions = []

        if message_type == 'exercise_request':
            suggestions = [
                "Would you like me to create a weekly workout schedule?",
                "Do you need form guidance for any of these exercises?",
                "Should we discuss nutrition to support your training?"
            ]
        elif message_type == 'motivation_needed':
            suggestions = [
                "Would you like to review your recent progress together?",
                "Shall we set some smaller, achievable goals?",
                "Would it help to talk about what's working well so far?"
            ]
        else:
            suggestions = [
                "What's your biggest fitness challenge right now?",
                "Would you like a personalized workout recommendation?",
                "How can I best support your fitness journey?"
            ]

        return suggestions[:3]  # Limit to 3 suggestions

    def generate_enhanced_follow_ups(self, message_type: str, memory_result: Dict) -> List[str]:
        """Generate follow-ups enhanced with memory insights"""
        suggestions = []
        user_context = memory_result['user_context']
        engagement = user_context['engagement_level']
        common_topics = user_context.get('common_topics', [])

        if message_type == 'exercise_request':
            suggestions = ["Would you like me to create a weekly workout schedule?"]
            if 'strength_training' in common_topics:
                suggestions.append("Ready to progress to more challenging strength exercises?")
            else:
                suggestions.append("Should we discuss proper form for these exercises?")

        elif message_type == 'motivation_needed':
            if engagement == 'highly_engaged':
                suggestions = ["Let's review the progress you've made so far"]
            else:
                suggestions = ["Would you like to set some small, achievable goals?"]
            suggestions.append("How can I best support your fitness journey?")

        else:
            if engagement == 'exploring':
                suggestions = ["What's your biggest fitness challenge right now?"]
            else:
                suggestions = ["Based on our conversations, would you like specific workout recommendations?"]
            suggestions.append("How can I best support your fitness journey?")

        return suggestions[:3]


# Test the agent system
def test_agent_system():
    """Test the multi-agent system"""
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from rag_system.core import FitnessRAGSystem

    print("Testing Multi-Agent System...")
    print("=" * 40)

    # Initialize RAG system and agents
    rag = FitnessRAGSystem()

    orchestrator = AgentOrchestrator(rag)

    # Test different message types
    test_messages = [
        ("Hello, I'm new to fitness and don't know where to start", "New user onboarding"),
        ("I want to work out my chest and arms today", "Exercise request"),
        ("I'm feeling really discouraged about my progress", "Motivation support"),
        ("Can you suggest some bodyweight exercises?", "Exercise query")
    ]

    async def run_tests():
        for message, description in test_messages:
            print(f"\n--- Testing: {description} ---")
            print(f"User: {message}")

            response = await orchestrator.process_message("test_user", message)

            print(f"AI Coach: {response['message'][:200]}...")
            print(f"Agents used: {', '.join(response['agents_consulted'])}")
            print(
                f"Suggestions: {response['follow_up_suggestions'][0] if response['follow_up_suggestions'] else 'None'}")

    # Run the async tests
    asyncio.run(run_tests())
    print("\nAgent system test completed!")


if __name__ == "__main__":
    test_agent_system()
