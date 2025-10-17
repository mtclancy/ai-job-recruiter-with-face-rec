# AI Virtual Assistant with Facial Recognition

A multi-modal AI assistant that combines facial recognition, computer vision, and conversational AI to create personalized interactions through real-time face detection and natural language processing.

## 🚀 Key Features

- **Real-time Facial Recognition**: Identifies and tracks individuals using dlib and OpenCV
- **Multi-modal AI Conversations**: Integrates OpenAI's GPT-4 with vision and speech capabilities
- **Vector-based Face Matching**: Uses pgvector for efficient similarity search and face embeddings
- **Voice Integration**: Speech-to-text transcription and text-to-speech synthesis
- **Conversation Memory**: Maintains context across sessions with conversation summarization
- **Modern Web Interface**: React/TypeScript frontend with real-time camera feed

## 🏗️ Architecture

### Backend Services
- **API Service** (`/api`): Flask-based REST API handling face detection, chat, and audio processing
- **Cron Jobs** (`/cron-jobs`): Background processing for face data aggregation and conversation summarization
- **Database**: PostgreSQL with pgvector extension for face embeddings and conversation storage

### Frontend
- **React/TypeScript**: Modern web interface with real-time camera capture
- **Tailwind CSS**: Responsive design with clean, professional UI
- **WebRTC**: Browser-based camera access and audio recording

### AI/ML Components
- **Face Detection**: dlib's HOG-based face detector with 68-point facial landmarks
- **Face Recognition**: ResNet-based face embeddings for identity matching
- **Conversational AI**: OpenAI GPT-4 with assistant API for contextual responses
- **Vector Search**: Cosine similarity matching for face recognition (threshold: 0.07)

## 🛠️ Technology Stack

### Backend
- **Python 3.x** with Flask framework
- **OpenCV** for computer vision and image processing
- **dlib** for facial landmark detection and recognition
- **OpenAI API** for GPT-4, embeddings, and speech services
- **PostgreSQL** with pgvector extension
- **SQLAlchemy** for database ORM

### Frontend
- **React 18** with TypeScript
- **Vite** for build tooling
- **Tailwind CSS** for styling
- **Lucide React** for icons

### Infrastructure
- **Docker** containerization
- **Docker Compose** for multi-service orchestration
- **pgAdmin** for database management

## 📊 Database Schema

The system uses a well-structured schema optimized for face recognition and conversation management:

- **`person`**: Stores individual profiles with face embeddings
- **`face`**: Temporary storage for new face detections
- **`conversations`**: Tracks conversation threads and assistant IDs
- **`conversation_summary`**: Stores summarized conversations with embeddings
- **`hiring_admin`**: Manages administrative access

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- OpenAI API key

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ai-job-recruiter-with-face-rec
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Add your OpenAI API key to .env
   ```

3. **Start the services**
   ```bash
   docker-compose up --build
   ```

4. **Access the application**
   - Web Interface: http://localhost:5173
   - API: http://localhost:5001
   - pgAdmin: http://localhost:8080

## 🔧 API Endpoints

### Face Detection
- `POST /detect-faces` - Process camera images for face detection
- `POST /save-image` - Save captured images

### Chat & AI
- `POST /chat/prompt_for_name` - Handle name collection for unknown faces
- `POST /chat/prompt_completion` - Process conversational interactions
- `POST /transcribe` - Convert audio to text

### Audio
- `GET /tts/audio/<audio_id>` - Retrieve generated speech audio

## 🎯 Use Cases

This system demonstrates practical applications of AI in:
- **Customer Service**: Personalized interactions based on face recognition
- **Security Systems**: Access control with facial authentication
- **Retail**: Customer recognition for personalized shopping experiences
- **Healthcare**: Patient identification and personalized care
- **Education**: Student attendance and personalized learning

## 🔍 Technical Highlights

- **Efficient Face Matching**: Uses cosine similarity with pgvector for sub-second face recognition
- **Modular Architecture**: Well-organized microservices design demonstrating separation of concerns
- **Real-time Processing**: WebSocket-like real-time face detection and response
- **Conversation Context**: Maintains conversation history with intelligent summarization

## 📈 Performance Considerations

- Face recognition threshold optimized for accuracy vs. false positives
- Vector indexing for fast similarity search
- Background processing for non-blocking operations
- Efficient image processing with OpenCV optimizations

## 🎓 Learning Objectives

This project demonstrates modern AI/ML engineering practices including:
- Clean architecture with separation of concerns
- Integration of multiple AI/ML technologies
- Database design with vector embeddings
- Modern frontend development with TypeScript
- Containerized development environment

---

*Built as a learning project to explore and demonstrate practical applications of computer vision, natural language processing, and conversational AI technologies.*
