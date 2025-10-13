# AI Fitness Coach

A full-stack AI-powered fitness coaching application built with multi-agent architecture, vector database for semantic exercise search, and real-time chat capabilities.

## Overview

This project demonstrates the integration of modern AI technologies with web development to create an intelligent fitness coaching system. The application uses multiple specialized AI agents that work together to provide personalized fitness guidance, workout plans, and nutritional advice.

## Features

- Multi-agent AI system with four specialized agents (Fitness Expert, Workout Planner, Nutrition Advisor, Motivation Coach)
- Semantic exercise search using ChromaDB vector database
- AI-generated personalized workout plans based on user mood and fitness goals
- Real-time conversational interface with the AI coach
- Comprehensive exercise library with 44+ exercises and detailed instructions
- Modern React frontend with responsive dark theme design
- RESTful API backend with JWT authentication

## Architecture

### Technology Stack

**Frontend**
- React.js 18
- Axios for API requests
- CSS3 with custom dark theme
- Deployed on AWS S3

**Backend**
- FastAPI (Python 3.10+)
- OpenAI GPT-4 API for language model
- ChromaDB for vector embeddings and semantic search
- JWT authentication middleware
- Custom request logging

**DevOps**
- GitHub Actions for CI/CD
- AWS S3 for static hosting
- ngrok for local development tunneling

### Project Structure

```
ai-fitness-coach/
├── frontend/              # React frontend application
│   ├── public/           # Static assets
│   └── src/
│       ├── components/   # React components
│       └── App.js        # Main application
├── agents/               # Multi-agent AI system
│   └── core.py          # Agent implementations
├── models/               # AI model interfaces
│   └── llm_interface.py # OpenAI GPT-4 wrapper
├── middleware/           # Request middleware
│   └── auth.py          # JWT authentication
├── utils/                # Utility functions
└── main.py              # FastAPI application entry point
```

## Getting Started

### Prerequisites

- Python 3.10 or higher
- Node.js 18 or higher
- npm or yarn package manager
- OpenAI API key
- (Optional) SerpAPI key for web search functionality

### Backend Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ai-fitness-coach
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
```

Edit the `.env` file and add your API keys:
```
OPENAI_API_KEY=your_openai_api_key_here
SERP_API_KEY=your_serpapi_key_here
LOG_LEVEL=INFO
```

5. Start the backend server:
```bash
python main.py
```

The API server will start on `http://localhost:8000`

### Frontend Installation

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

The application will open at `http://localhost:3000`

## API Documentation

### Authentication

**POST /auth/demo-token**
- Description: Generate a demo JWT token for testing
- Response: JWT access token

### Chat

**POST /chat**
- Description: Send a message to the AI fitness coach
- Headers: Authorization: Bearer {token}
- Body: `{ "user_id": "string", "message": "string" }`
- Response: AI-generated response

### Workout Generation

**POST /generate-daily-workout**
- Description: Generate a personalized workout plan
- Headers: Authorization: Bearer {token}
- Body: `{ "user_id": "string", "message": "string" }`
- Response: Detailed workout plan

### Exercise Search

**GET /exercises/search**
- Description: Search for exercises using semantic similarity
- Headers: Authorization: Bearer {token}
- Query Parameters: `query` (string), `limit` (integer)
- Response: Array of relevant exercises with relevance scores

### System Status

**GET /system/status**
- Description: Check backend health and configuration
- Response: System status information

## Deployment

### Frontend Deployment

The frontend is configured for automatic deployment to AWS S3 using GitHub Actions. On every push to the main branch, the CI/CD pipeline will:

1. Install dependencies
2. Build the production bundle
3. Deploy to S3
4. Invalidate cache

Manual deployment:
```bash
cd frontend
npm run build
./deploy_frontend.sh
```

### Backend Deployment Options

**Option 1: Local with ngrok (Development)**
```bash
# Terminal 1: Start backend
python main.py

# Terminal 2: Expose via ngrok
ngrok http 8000
```

**Option 2: AWS EC2 (Production)**
Deploy the backend to an EC2 instance for 24/7 availability.

**Option 3: AWS Lambda (Serverless)**
Use the provided Dockerfile for containerized deployment.

## Development Notes

### Multi-Agent System

The application implements a multi-agent architecture where four specialized AI agents collaborate:

1. **Fitness Expert Agent**: Provides scientific information about exercises, form, and training principles
2. **Workout Planner Agent**: Creates structured workout routines based on user goals
3. **Nutrition Advisor Agent**: Offers dietary guidance and meal planning
4. **Motivation Coach Agent**: Provides encouragement and mental health support

### Vector Database

ChromaDB is used for semantic exercise search. When a user searches for exercises, the query is converted to embeddings and matched against pre-computed exercise embeddings, returning the most relevant results based on semantic similarity rather than keyword matching.

### Authentication

The application uses JWT (JSON Web Tokens) for authentication. In the current implementation, a demo token endpoint is provided for testing purposes. For production use, implement proper user registration and login flows.

## Testing

Run the test suite:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=. --cov-report=html
```

## Code Quality

Lint Python code:
```bash
flake8 .
black --check .
```

Format Python code:
```bash
black .
```

## Future Enhancements

- User authentication and profile management
- Workout history and progress tracking
- Integration with fitness wearables
- Nutrition tracking and meal logging
- Social features (workout sharing, community challenges)
- Mobile application using React Native
- Advanced analytics and progress visualization
- Payment integration for premium features

## Performance Considerations

- Frontend uses code splitting and lazy loading
- API responses are cached where appropriate
- Vector database queries are optimized for sub-second response times
- Static assets are served from CDN with appropriate cache headers

## Security

- API keys are stored in environment variables
- JWT tokens used for API authentication
- CORS configured for web application origin
- Input validation on all API endpoints
- Rate limiting implemented on sensitive endpoints

## Live Demo

**Frontend**: http://ai-fitness-coach-1760309982.s3-website-us-east-1.amazonaws.com

Note: Backend requires local setup or deployed instance for full functionality.

## License

MIT License

## Author

Abdul Hannan Akbar Sandhu

## Acknowledgments

- OpenAI for GPT-4 API access
- ChromaDB for vector database solution
- FastAPI framework for backend development
- React community for frontend libraries
- AWS for hosting infrastructure
