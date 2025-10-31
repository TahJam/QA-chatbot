"""Chat endpoint for Q&A interactions."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.models import ChatRequest, ChatResponse, ChatMessage, SourceDocument
from backend.services import chat_service
from backend.utils.session_manager import session_manager
from backend.utils.logger import setup_logger

router = APIRouter(prefix="/api", tags=["chat"])
logger = setup_logger(__name__)


class FeedbackRequest(BaseModel):
    """Request model for feedback on rewritten questions"""
    session_id: str
    feedback: str  # 'yes' or 'no'
    rewritten_query: str


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Process a user query through the RAG graph with query evaluation.
    
    If the query is unclear or no relevant documents are found,
    the backend will suggest a rewritten question and await user feedback.
    
    Args:
        request: ChatRequest containing session_id and query
        
    Returns:
        ChatResponse with assistant response, message history, and awaiting_feedback flag
    """
    try:
        logger.info(f"Processing chat request for session: {request.session_id}")
        
        # Validate session
        session = session_manager.get_session(request.session_id)
        if not session:
            logger.warning(f"Session not found or expired: {request.session_id}")
            raise HTTPException(
                status_code=404,
                detail="Session not found or has expired"
            )
        
        # Process query through graph
        response_text, updated_history, source_documents, awaiting_feedback, rewritten_query = chat_service.process_user_query(
            session.graph,
            request.query,
            session.message_history
        )
        
        # Update session message history
        session.message_history = updated_history
        logger.info(f"Query processed successfully for session: {request.session_id}")
        
        # Format sources
        sources = []
        if source_documents:
            for doc in source_documents:
                sources.append(SourceDocument(
                    content=doc.page_content if hasattr(doc, 'page_content') else str(doc),
                    metadata=doc.metadata if hasattr(doc, 'metadata') else {}
                ))
        
        # Convert message history to ChatMessage format
        message_history = [
            ChatMessage(role=msg.get("role", "user"), content=msg.get("content", ""))
            for msg in updated_history
        ]
        
        response = ChatResponse(
            session_id=request.session_id,
            response=response_text,
            sources=sources,
            message_history=message_history
        )
        
        # Add feedback info if awaiting feedback
        if awaiting_feedback:
            response.awaiting_feedback = True
            response.rewritten_query = rewritten_query
        
        return response
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing chat request: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process query: {str(e)}"
        )


@router.post("/chat/feedback", response_model=ChatResponse)
async def chat_feedback(request: FeedbackRequest):
    """
    Handle user feedback on rewritten question.
    
    If user says 'yes', the rewritten question is processed.
    If user says 'no', user is asked to clarify.
    
    Args:
        request: FeedbackRequest containing session_id, feedback, and rewritten_query
        
    Returns:
        ChatResponse with assistant response and message history
    """
    try:
        logger.info(f"Processing feedback for session: {request.session_id}")
        
        # Validate session
        session = session_manager.get_session(request.session_id)
        if not session:
            logger.warning(f"Session not found or expired: {request.session_id}")
            raise HTTPException(
                status_code=404,
                detail="Session not found or has expired"
            )
        
        # Handle feedback
        response_text, updated_history, source_documents, awaiting_feedback, rewritten_query = chat_service.handle_feedback(
            session.graph,
            request.feedback,
            session.message_history,
            request.rewritten_query
        )
        
        # Update session message history
        session.message_history = updated_history
        logger.info(f"Feedback processed successfully for session: {request.session_id}")
        
        # Format sources
        sources = []
        if source_documents:
            for doc in source_documents:
                sources.append(SourceDocument(
                    content=doc.page_content if hasattr(doc, 'page_content') else str(doc),
                    metadata=doc.metadata if hasattr(doc, 'metadata') else {}
                ))
        
        # Convert message history to ChatMessage format
        message_history = [
            ChatMessage(role=msg.get("role", "user"), content=msg.get("content", ""))
            for msg in updated_history
        ]
        
        response = ChatResponse(
            session_id=request.session_id,
            response=response_text,
            sources=sources,
            message_history=message_history
        )
        
        # Add feedback info if awaiting feedback
        if awaiting_feedback:
            response.awaiting_feedback = True
            response.rewritten_query = rewritten_query
        
        return response
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing feedback: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process feedback: {str(e)}"
        )
