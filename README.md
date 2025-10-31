# LangChain RAG Agent - Web-Based Q&A Chatbot

A modern web-based question-answering chatbot powered by LangChain, LangGraph, and Google's Generative AI. Upload documents via URL, ask questions, and get intelligent answers with source document references.

## 🎯 Project Overview

This application implements a **Retrieval-Augmented Generation (RAG)** system with an intelligent query evaluation mechanism. Users can upload web documents, ask follow-up questions, and receive answers grounded in the uploaded content. The system intelligently evaluates query clarity and document relevance, providing user feedback when queries need clarification.

### Key Features

- **URL-based Document Upload** - Load and index documents from URLs
- **Intelligent Q&A** - Ask questions and get answers with source references
- **Query Evaluation** - Automatic clarity and relevance assessment
- **User Feedback** - Interactive clarification for ambiguous queries
- **Session Management** - Automatic session cleanup with configurable timeouts
- **Conversation Context** - Full message history maintained across questions
- **Follow-up Questions** - Ask related questions with full context awareness

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+ (for frontend)
- Google API Key (for Generative AI)

### Backend Setup

1. **Install Dependencies**
    ```bash
    pip install -r backend/requirements.txt
    ```

2. **Configure Environment Variables**
Create a `.env` file in the root directory by copying the `.env.example` file and filling in the values.
    ```bash
    cp .env.example .env
    ```

    All configuration is managed through environment variables in `.env`:

    | Variable | Default | Description |
    |----------|---------|-------------|
    | `LLM_MODEL` | `google_genai:gemini-2.5-flash-lite` | LLM model to use |
    | `EMBEDDING_MODEL` | `models/gemini-embedding-001` | Embedding model |
    | `GOOGLE_API_KEY` | - | Google API key (required) |
    | `SESSION_TIMEOUT_MINUTES` | 60 | Session inactivity timeout |
    | `SESSION_CLEANUP_INTERVAL_MINUTES` | 5 | Cleanup task interval |
    | `CHUNK_SIZE` | 1000 | Document chunk size |
    | `CHUNK_OVERLAP` | 200 | Overlap between chunks |
    | `RETRIEVER_K` | 2 | Number of documents to retrieve |
    | `FRONTEND_URL` | `http://localhost:5173` | Frontend URL for CORS |

3. **Start Backend Server**
    ```bash
    python -m backend.main
    ```

Backend will be available at: `http://localhost:8000`

### Frontend Setup
Start a new terminal and navigate to the frontend directory.
1. **Install Dependencies**
    ```bash
    cd frontend
    npm install
    ```

2. **Start Development Server**
    ```bash
    npm run dev
    ```

Frontend will be available at: `http://localhost:5173`

### Testing the Application

1. **Open Frontend**
   - Navigate to http://localhost:5173

2. **Upload a Document**
   - Enter a URL that contains text, like a blog post or article
   - Click "Upload Document"

3. **Ask Questions**
   - Type your question in the chat input field
   - View response with source documents

4. **Follow-up Questions**
   - Ask related questions with full context awareness
   - System maintains conversation context

## 🛠️ Technology Stack

### Backend
- **FastAPI** - Modern web framework
- **LangChain** - LLM framework
- **LangGraph** - Graph-based agent orchestration
- **Google Generative AI** - LLM and embeddings
- **Pydantic** - Data validation
- **BeautifulSoup** - HTML parsing
- **Uvicorn** - ASGI server

### Frontend
- **React 18** - UI framework
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **Axios** - HTTP client
- **Lucide React** - Icons

## 📚 API Endpoints

### Upload Document
```
POST /api/upload
Request: { "url": "https://example.com/article" }
Response: { "session_id": "uuid", "status": "completed", "message": "..." }
```

### Chat Query
```
POST /api/chat
Request: { "session_id": "uuid", "query": "Your question?" }
Response: { 
  "session_id": "uuid",
  "response": "Answer text",
  "sources": [...],
  "message_history": [...],
  "awaiting_feedback": false,
  "rewritten_query": ""
}
```

### Chat Feedback
```
POST /api/chat/feedback
Request: { "session_id": "uuid", "feedback": "yes/no", "rewritten_query": "..." }
Response: { "session_id": "uuid", "response": "...", ... }
```

### Session Status
```
GET /api/session/{session_id}
Response: { "session_id": "uuid", "created_at": "...", "last_activity": "...", "message_count": 5, "status": "active" }
```

### Delete Session
```
DELETE /api/session/{session_id}
Response: { "status": "deleted", "message": "Session cleaned up successfully" }
```

### Health Check
```
GET /health
Response: { "status": "healthy", "active_sessions": 0 }
```



## 🚧 Work in Progress

This project is **actively under development**. The current implementation includes:

- URL-based document upload
- Vector store indexing
- RAG-based question answering
- Query evaluation and feedback
- Session management
- Full-stack web application

### Planned Features
🔜 **File Upload Support**
- Support for text files (.txt, .pdf, .docx, etc.)
- Drag-and-drop file upload
- Multiple file upload
- File processing pipeline

🔜 **Document Summarization**
- Summarize button for uploaded documents
- Generate summaries of all docs
- Extract key points and insights
- Multi-document summary

🔜 **Chat History & Persistence**
- Save chats for future reference
- Load previous conversations
- Export chat history
- Search chat history

🔜 **Vector Store Persistence**
- Transfer in-memory vector store to Pinecone
- Automatic transfer on session end/expiration
- Retrieve stored vectors for future sessions

🔜 **Additional Enhancements**
- User authentication
- Multiple document sources
- Advanced search filters
- Analytics and usage tracking
- Performance optimization
- Caching layer

## 🐛 Known Issues & Fixes

### Recent Fixes
-  Follow-up questions now correctly answer the current question (not the first one)
-  Query evaluation system properly routes unclear queries
-  Feedback response formatting fixed (no more JSON body in response)

## 🤝 Contributing

This is a personal project, but contributions and suggestions are welcome!

## 📝 License

This project is provided as-is for educational and personal use.

## 🔗 Resources

- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Google Generative AI](https://ai.google.dev/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)

## 📧 Contact

For questions or feedback, feel free to reach out.

---

**Last Updated:** October 31, 2025

**Status:** 🚧 Work in Progress

**Current Version:** 0.2.0