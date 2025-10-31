"""Service for processing chat queries through the graph."""
from typing import Optional, Tuple, List, Dict


def process_user_query(graph, query: str, message_history: list, rewritten_query: str = None):
    """
    Execute a user query through the graph with conversation context.
    
    Args:
        graph: The compiled LangGraph instance
        query: The user's query
        message_history: List of previous messages for context
        rewritten_query: Optional rewritten query to use instead of original
        
    Returns:
        Tuple of (response_text, updated_message_history, source_documents, awaiting_feedback, rewritten_query)
    """
    # Add user query to message history
    messages = message_history + [{"role": "user", "content": query}]
    
    # Prepare graph input state
    graph_input = {
        "messages": messages,
        "curr_query": rewritten_query if rewritten_query else query,
        "rewritten_query": "",
        "awaiting_feedback": False
    }
    
    # Execute graph
    result = None
    source_documents = []
    awaiting_feedback = False
    rewritten = ""
    
    for chunk in graph.stream(graph_input):
        for node, update in chunk.items():
            result = update
            
            # Check if awaiting feedback
            if 'awaiting_feedback' in update:
                awaiting_feedback = update['awaiting_feedback']
            
            # Store rewritten query if available
            if 'rewritten_query' in update:
                rewritten = update['rewritten_query']
            
            # Extract source documents if available
            if 'messages' in update and len(update['messages']) > 0:
                last_message = update['messages'][-1]
                # Check if this is a tool message with artifacts (source documents)
                if hasattr(last_message, 'artifact') and last_message.artifact:
                    source_documents = last_message.artifact
    
    # Extract final response
    if result and 'messages' in result:
        final_message = result['messages'][-1]
        response_text = final_message.content if hasattr(final_message, 'content') else str(final_message)
    else:
        response_text = "No response generated"
    
    # Clean up rewritten query if it's not a simple string
    if isinstance(rewritten, list):
        rewritten = rewritten[-1] if rewritten else ""
    rewritten = str(rewritten).strip().strip("'\"") if rewritten else ""
    
    # Update message history with assistant response
    updated_history = messages + [{"role": "assistant", "content": response_text}]
    
    return response_text, updated_history, source_documents, awaiting_feedback, rewritten


def handle_feedback(graph, feedback: str, message_history: list, rewritten_query: str):
    """
    Handle user feedback on rewritten question.
    
    Args:
        graph: The compiled LangGraph instance
        feedback: User's feedback ('yes' or 'no')
        message_history: Current message history
        rewritten_query: The rewritten query that was suggested
        
    Returns:
        Tuple of (response_text, updated_message_history, source_documents, awaiting_feedback, rewritten_query)
    """
    if feedback.lower() == "yes":
        # User accepted the rewritten question, process it
        return process_user_query(graph, rewritten_query, message_history, rewritten_query)
    else:
        # User rejected the rewritten question, ask them to clarify
        response_text = "Please rephrase your question more clearly so I can better understand what you're asking."
        updated_history = message_history + [
            {"role": "user", "content": feedback},
            {"role": "assistant", "content": response_text}
        ]
        return response_text, updated_history, [], False, ""


def format_response(response_text: str, source_documents: list = None):
    """
    Format the response for API output.
    
    Args:
        response_text: The response text from the graph
        source_documents: Optional list of source documents
        
    Returns:
        Dictionary with formatted response and sources
    """
    sources = []
    if source_documents:
        for doc in source_documents:
            sources.append({
                "content": doc.page_content if hasattr(doc, 'page_content') else str(doc),
                "metadata": doc.metadata if hasattr(doc, 'metadata') else {}
            })
    
    return {
        "response": response_text,
        "sources": sources
    }
