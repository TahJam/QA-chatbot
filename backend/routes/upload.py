"""Upload endpoint for document processing."""
from fastapi import APIRouter, HTTPException
from backend.models import UploadRequest, UploadResponse
from backend.services import document_service, vector_service, graph_service
from backend.utils.session_manager import session_manager
from backend.utils.logger import setup_logger

router = APIRouter(prefix="/api", tags=["upload"])
logger = setup_logger(__name__)


@router.post("/upload", response_model=UploadResponse)
async def upload_document(request: UploadRequest):
    """
    Upload and process a document from a URL.
    
    Args:
        request: UploadRequest containing the URL
        
    Returns:
        UploadResponse with session ID and status
    """
    try:
        url = str(request.url)
        logger.info(f"Processing upload for URL: {url}")
        
        # Load and parse the document
        docs = document_service.load_and_parse_url(url)
        logger.info(f"Loaded {len(docs)} documents from URL")
        
        # Split documents
        all_splits = document_service.split_documents(docs)
        logger.info(f"Split documents into {len(all_splits)} chunks")
        
        # Create vector store and add documents
        vector_store = vector_service.create_vector_store()
        doc_ids = vector_service.add_documents_to_store(vector_store, all_splits)
        logger.info(f"Added {len(doc_ids)} documents to vector store")
        
        # Create and compile graph
        graph = graph_service.create_graph(vector_store)
        logger.info("Graph created and compiled successfully")
        
        # Create session
        session_id = session_manager.create_session(vector_store, graph)
        logger.info(f"Session created with ID: {session_id}")
        
        return UploadResponse(
            session_id=session_id,
            status="completed",
            message="Document loaded and indexed successfully"
        )
    
    except Exception as e:
        logger.error(f"Error processing upload: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Failed to process document: {str(e)}"
        )
