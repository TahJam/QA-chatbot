"""Service for loading and processing documents from URLs."""
import bs4
from langchain_community.document_loaders import WebBaseLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from backend.config import settings


def load_and_parse_url(url: str):
    """
    Load and parse a URL using BeautifulSoup.
    
    Args:
        url: The URL to load
        
    Returns:
        List of documents loaded from the URL
        
    Raises:
        Exception: If the URL cannot be loaded or parsed
    """
    try:
        # Only keep post title, headers, and content from the full HTML.
        bs4_strainer = bs4.SoupStrainer(class_=("post-title", "post-header", "post-content"))
        loader = WebBaseLoader(web_path=url, bs_kwargs={"parse_only": bs4_strainer})
        docs = loader.load()
        return docs
    except Exception as e:
        raise Exception(f"Failed to load URL {url}: {str(e)}")


def split_documents(docs: list):
    """
    Split documents into chunks using RecursiveCharacterTextSplitter.
    
    Args:
        docs: List of documents to split
        
    Returns:
        List of split documents
    """
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        add_start_index=True,
    )
    all_splits = text_splitter.split_documents(docs)
    return all_splits
