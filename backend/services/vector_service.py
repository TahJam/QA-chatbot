"""Service for managing vector store operations."""
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore
from backend.config import settings


def create_vector_store():
    """
    Create and initialize an in-memory vector store with embeddings.
    
    Returns:
        InMemoryVectorStore instance
    """
    embeddings = GoogleGenerativeAIEmbeddings(model=settings.embedding_model)
    vector_store = InMemoryVectorStore(embeddings)
    return vector_store


def add_documents_to_store(vector_store, docs: list):
    """
    Add documents to the vector store.
    
    Args:
        vector_store: The vector store to add documents to
        docs: List of documents to add
        
    Returns:
        List of document IDs that were added
    """
    doc_ids = vector_store.add_documents(docs)
    return doc_ids


def get_retriever(vector_store):
    """
    Get a retriever from the vector store.
    
    Args:
        vector_store: The vector store to create a retriever from
        
    Returns:
        Retriever instance
    """
    retriever = vector_store.as_retriever()
    return retriever
