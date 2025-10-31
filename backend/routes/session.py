"""Session management endpoints."""
from fastapi import APIRouter, HTTPException
from backend.models import SessionStatusResponse
from backend.utils.session_manager import session_manager
from backend.utils.logger import setup_logger

router = APIRouter(prefix="/api", tags=["session"])
logger = setup_logger(__name__)


@router.get("/session/{session_id}", response_model=SessionStatusResponse)
async def get_session_status(session_id: str):
    """
    Get status information for a session.
    
    Args:
        session_id: The session ID
        
    Returns:
        SessionStatusResponse with session information
    """
    try:
        status = session_manager.get_session_status(session_id)
        if not status:
            logger.warning(f"Session not found: {session_id}")
            raise HTTPException(
                status_code=404,
                detail="Session not found or has expired"
            )
        
        return SessionStatusResponse(**status)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving session status: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve session status: {str(e)}"
        )


@router.delete("/session/{session_id}")
async def delete_session(session_id: str):
    """
    Delete a session and cleanup resources.
    
    Args:
        session_id: The session ID to delete
        
    Returns:
        Dictionary with status and message
    """
    try:
        deleted = session_manager.delete_session(session_id)
        if not deleted:
            logger.warning(f"Session not found for deletion: {session_id}")
            raise HTTPException(
                status_code=404,
                detail="Session not found"
            )
        
        logger.info(f"Session deleted: {session_id}")
        return {
            "status": "deleted",
            "message": "Session cleaned up successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting session: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete session: {str(e)}"
        )
