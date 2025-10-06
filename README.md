# Personal Assistant with Knowledge Graph

A personal assistant application that uses Neo4j knowledge graphs to store and retrieve contextual information, powered by LangGraph for conversation management and Google Gemini for free AI inference.

## 🏗️ Architecture

### Backend (FastAPI + Python)
- **FastAPI**: Modern web framework with automatic API documentation
- **Neo4j**: Graph database for storing relationships and context
- **LangGraph**: Conversation flow management and agent orchestration
- **Google Gemini**: Free AI model via Google AI Studio
- **LangChain**: LLM integration and prompt management

### Frontend (Next.js + TypeScript)
- **Next.js 14**: React framework with server-side rendering
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first styling
- **D3.js**: Knowledge graph visualization
- **Real-time chat interface**

### Key Features
- **Knowledge Graph Storage**: Stores personal information, relationships, and preferences
- **Context-Aware Conversations**: Uses graph data to provide personalized responses
- **Entity Extraction**: Automatically extracts and stores entities from conversations
- **Real-time Chat**: Modern chat interface with context visualization
- **Free AI Integration**: Uses Google Gemini for completely free inference

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Google API Key (free from [Google AI Studio](https://makersuite.google.com/app/apikey))

### Setup Instructions

1. **Clone the repository:**
```bash
git clone <your-repo>
cd kg_project
```

2. **Get your Google API Key:**
   - Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Create a new API key (completely free)
   - Copy the key for the next step

3. **Configure environment variables:**
```bash
# Copy the example environment file
cp backend/.env.example backend/.env

# Edit the .env file and add your Google API key
nano backend/.env
# Set: GOOGLE_API_KEY=your-actual-api-key-here
```

4. **Start the application:**
```bash
# Start all services (Neo4j database, backend, frontend)
docker-compose up -d

# Check if services are running
docker-compose ps
```

5. **Initialize the knowledge graph:**
```bash
# Initialize the database schema
curl -X POST http://localhost:8000/api/v1/knowledge/initialize
```

3. Access the application:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Neo4j Browser: http://localhost:7474 (neo4j/password)

### Option 2: Manual Setup

#### Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Start the backend
uvicorn app.main:app --reload
```

#### Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start the frontend
npm run dev
```

#### Database Setup
```bash
# Start Neo4j
docker run -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password \
  neo4j:5.15-community

# Start Ollama
docker run -p 11434:11434 ollama/ollama:latest
docker exec -it <container_id> ollama pull llama3.1:8b
```

## 📖 Usage

### Basic Chat
1. Open http://localhost:3000
2. Start chatting with the assistant
3. The system will automatically extract entities and store them in the knowledge graph

### Example Conversations
```
User: "Hi, I'm John. I work at TechCorp as a software engineer and I love hiking."
Assistant: "Nice to meet you, John! I'll remember that you work as a software engineer at TechCorp and enjoy hiking. Is there anything specific about your work or hiking interests you'd like to discuss?"

User: "What do you know about me?"
Assistant: "Based on our conversation, I know that you're John, you work as a software engineer at TechCorp, and you enjoy hiking. Would you like to tell me more about yourself?"
```

### API Endpoints

#### Chat
- `POST /api/v1/chat` - Send a message to the assistant
- `GET /api/v1/chat/history` - Get conversation history

#### Knowledge Management
- `POST /api/v1/knowledge/person` - Add person information
- `POST /api/v1/knowledge/relationship` - Create relationships
- `GET /api/v1/knowledge/entities` - List all entities
- `GET /api/v1/knowledge/search` - Search knowledge graph
- `POST /api/v1/knowledge/initialize` - Initialize schema

#### Health
- `GET /api/v1/health` - Check service health

## 🛠️ Development

### Project Structure
```
kg_project/
├── backend/
│   ├── app/
│   │   ├── api/routes/          # API endpoints
│   │   ├── core/                # Configuration
│   │   ├── database/            # Database connections
│   │   └── services/            # Business logic
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/                 # Next.js app directory
│   │   └── components/          # React components
│   ├── package.json
│   └── Dockerfile
└── docker-compose.yml
```

### Adding New Features

#### Backend
1. Add new routes in `backend/app/api/routes/`
2. Implement business logic in `backend/app/services/`
3. Update the knowledge graph schema if needed

#### Frontend
1. Create new components in `frontend/src/components/`
2. Add new pages in `frontend/src/app/`
3. Update API calls as needed

### Knowledge Graph Schema

The system uses the following Neo4j node types:
- `Person`: Represents users and people
- `Entity`: General entities (places, organizations, etc.)
- `Memory`: Conversation memories

Relationships:
- `RELATES_TO`: Person to Entity relationships
- `MENTIONS`: Memory to Entity connections

## 🐛 Troubleshooting

### Common Issues

1. **Ollama model not found**
   ```bash
   docker exec -it kg_ollama ollama pull llama3.1:8b
   ```

2. **Neo4j connection failed**
   - Check if Neo4j is running on port 7687
   - Verify credentials (neo4j/password)

3. **Frontend can't connect to backend**
   - Ensure backend is running on port 8000
   - Check CORS configuration

### Logs
```bash
# View all service logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f neo4j
docker-compose logs -f ollama
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🚧 Roadmap

- [ ] Add knowledge graph visualization
- [ ] Implement user authentication
- [ ] Add voice interface
- [ ] Support for multiple users
- [ ] Enhanced entity extraction
- [ ] Export/import knowledge base
- [ ] Mobile app
- [ ] Integration with external APIs (Calendar, Email, etc.)

## 💡 Ideas for Enhancement

1. **Knowledge Graph Visualization**: Interactive D3.js visualization
2. **Smart Reminders**: Context-aware reminders based on stored information
3. **Document Processing**: Upload and extract information from documents
4. **Integration Hub**: Connect with calendars, emails, notes apps
5. **Multi-modal**: Support for images and voice input
6. **Collaborative**: Share knowledge graphs with family/team