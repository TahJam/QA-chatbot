"""Service for creating and managing the LangGraph RAG graph."""
from langchain.chat_models import init_chat_model
from langchain_core.tools.retriever import create_retriever_tool
from langchain.agents import create_agent
from langchain.agents.middleware import dynamic_prompt
from langchain.agents import AgentState
from langchain.messages import MessageLikeRepresentation
from pydantic import BaseModel, Field
from typing import Literal
from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.prebuilt import ToolNode, tools_condition
from backend.config import settings


# Initialize LLM once
llm = init_chat_model(settings.llm_model)


# Schema to keep track of the query and feedback
class RAGState(MessagesState):
    curr_query: str = ""
    rewritten_query: str = ""
    awaiting_feedback: bool = False
    quality_score: str = ""  # 'good' or 'bad'

# Query Evaluation Schema
class QueryEvaluation(BaseModel):
    """Evaluate if a query is clear and has good intent"""
    clarity_score: str = Field(description="'good' if query is clear and has clear intent, 'bad' if unclear or ambiguous")
    reasoning: str = Field(description="Brief explanation of why the query is good or bad")

# Document Relevance Schema
class DocumentRelevance(BaseModel):
    """Evaluate if retrieved documents are relevant"""
    has_relevant_docs: str = Field(description="'yes' if relevant documents found, 'no' if no relevant documents")

# Grading Documents Schema
class GradeDocuments(BaseModel):
    """Grade the documents using a binary score (yes or no) for relevance determination"""
    bin_score: str = Field(description="Relevance score: 'yes' if relevant, 'no' if not relevant")


# Prompts
QUERY_CLARITY_PROMPT = (
    "Evaluate the clarity and intent of the following user query. "
    "A 'good' query has clear meaning and specific intent. "
    "A 'bad' query is vague, ambiguous, or lacks clear intent.\n"
    "Query: {question}\n"
    "Provide your evaluation by returning a single word: 'good' or 'bad'."
)

DOCUMENT_RELEVANCE_PROMPT = (
    "You are evaluating if the retrieved documents contain relevant information. \n"
    "Here are the retrieved documents: \n\n {context} \n\n"
    "Here is the user question: {question} \n"
    "Determine if the documents contain relevant information to answer the question. "
    "Give a score 'yes' if relevant documents are found, 'no' if no relevant documents."
)

GRADE_PROMPT = (
    "You are a grader assessing relevance of a retrieved document to a user question. \n "
    "Here is the retrieved document: \n\n {context} \n\n"
    "Here is the user question: {question} \n"
    "If the document contains keyword(s) or semantic meaning related to the user question, grade it as relevant. \n"
    "Give a binary score 'yes' or 'no' score to indicate whether the document is relevant to the question."
)

REWRITE_PROMPT = (
    "Look at the input and try to reason about the underlying semantic intent / meaning.\n"
    "Here is the initial question:"
    "\n ------- \n"
    "{question}"
    "\n ------- \n"
    "Formulate and return an improved question that is clearer and more specific:"
)

GENERATE_PROMPT = (
    "You are a helpful assistant for question-answering tasks. "
    "Use the following pieces of retrieved context to answer the question. "
    "If you don't know the answer, just say that you don't know. "
    "Use up to three sentences and keep the answer detailed but concise.\n"
    "Question: {question} \n"
    "Context: {context}"
)


def evaluate_query_clarity(state: RAGState):
    """
    Evaluate if the user query is clear and has good intent.
    Returns 'good' if query is clear, 'bad' if unclear or ambiguous.
    """
    question = state.get("curr_query", get_question(state['messages']))
    prompt = QUERY_CLARITY_PROMPT.format(question=question)
    res = llm.with_structured_output(QueryEvaluation).invoke([{"role":"user", "content": prompt}])
    return res.clarity_score


def evaluate_document_relevance(state: RAGState):
    """
    Evaluate if retrieved documents contain relevant information.
    Returns 'yes' if relevant docs found, 'no' if no relevant documents.
    """
    question = state.get("curr_query", get_question(state['messages']))
    # Get the last tool message (retrieved documents)
    context = ""
    for msg in reversed(state['messages']):
        if hasattr(msg, 'type') and msg.type == 'tool':
            context = msg.content
            break
        elif isinstance(msg, dict) and msg.get('role') == 'tool':
            context = msg.get('content', '')
            break
    
    if not context:
        return "no"
    
    prompt = DOCUMENT_RELEVANCE_PROMPT.format(question=question, context=context)
    res = llm.with_structured_output(DocumentRelevance).invoke([{"role":"user", "content": prompt}])
    return res.has_relevant_docs


def evaluate_query_quality(state: RAGState) -> Literal["generate_answer", "rewrite_question"]:
    """
    Node that evaluates overall query quality.
    Returns the next step of the workflow based on the evaluation.
    """
    clarity = evaluate_query_clarity(state)
    relevance = evaluate_document_relevance(state)
    
    if clarity == "good" and relevance == "yes":
        quality_score = "good"
    else:
        quality_score = "bad"
    
    return "generate_answer" if quality_score == "good" else "rewrite_question"


def ask_for_feedback(state: RAGState):
    """
    Ask user for feedback on the rewritten question.
    Returns a system message asking if the rewritten question is correct.
    """
    rewritten = state.get("rewritten_query", "")
    
    # Ensure rewritten is a string
    if isinstance(rewritten, list):
        rewritten = rewritten[-1] if rewritten else ""
    rewritten = str(rewritten).strip().strip("'\"")
    
    feedback_msg = (
        f"I rewrote your question as: '{rewritten}'\n"
        f"Is this what you meant? (Reply with 'yes' or 'no')"
    )
    return {
        'messages': [{"role": "assistant", "content": feedback_msg}],
        'awaiting_feedback': True,
        'rewritten_query': rewritten
    }


def generate_query_or_respond(state: RAGState, retriever_tool):
    """
    Call the model to generate a response based on the current state. Given the question, 
    it will decide to either retrieve information or respond to the user.
    """
    query = state.get("curr_query", get_question(state['messages']))
    msgs = [{"role":"user", "content": query}]
    res = llm.bind_tools(tools=[retriever_tool]).invoke(msgs)
    return {'messages': [res]}


def grade_documents(state: MessagesState):
    """Determine whether the retrieved documents are relevant to the user's question"""
    # Find the last user message (current question)
    question = get_question(state['messages'])
    
    context = state['messages'][-1].content
    prompt = GRADE_PROMPT.format(question=question, context=context)
    res = (llm.with_structured_output(GradeDocuments).invoke([{"role":"user", "content": prompt}]))
    score = res.bin_score

    return "generate_answer" if score == "yes" else "rewrite_question"


def rewrite_question(state: RAGState):
    """Rewrite the user's question to improve its relevance to the retrieved documents"""
    # Find the last user message (current question)
    question = state.get("curr_query", get_question(state['messages']))
    
    prompt = REWRITE_PROMPT.format(question=question)
    res = llm.invoke([{"role":"user", "content": prompt}])
    
    # Extract rewritten query - handle both string and complex content
    rewritten = res.content if isinstance(res.content, str) else str(res.content)
    
    # If the rewritten query is a list or contains extra formatting, extract just the last line
    if isinstance(rewritten, list):
        rewritten = rewritten[-1] if rewritten else ""
    
    # Clean up the rewritten query - remove extra quotes and formatting
    rewritten = rewritten.strip().strip("'\"")
    
    return {
        'messages': [{"role": "assistant", "content": f"Is this what you meant to ask: '{rewritten}'"}],
        'rewritten_query': rewritten
    }


def generate_answer(state: MessagesState):
    """Generate an answer to the user's question using the retrieved context"""
    # Find the last user message (current question)
    question = get_question(state['messages'])
    
    context = state['messages'][-1].content
    prompt = GENERATE_PROMPT.format(question=question, context=context)
    res = llm.invoke([{"role":"user", "content": prompt}])
    return {'messages': [res]}

def get_question(messages):
    """Get the last user message (current question) from the message history"""
    # Find the last user message (current question)
    question = None
    for msg in reversed(messages):
        if hasattr(msg, 'type') and msg.type == 'human':
            question = msg.content
            break
        elif isinstance(msg, dict) and msg.get('role') == 'user':
            question = msg.get('content')
            break
    
    if not question:
        question = messages[0].content
    return question

def create_graph(vector_store):
    """
    Create and compile the LangGraph RAG graph with query evaluation.
    
    Flow:
    1. generate_query_or_respond - LLM decides to retrieve or respond
    2. retrieve - Get documents from vector store
    3. evaluate_query_quality - Check if query is clear AND docs are relevant
       - If 'good': proceed to generate_answer
       - If 'bad': proceed to rewrite_question
    4. rewrite_question - Rewrite unclear query and ask for user feedback
    5. User feedback handling - If yes, restart with rewritten query; if no, ask user to clarify
    6. generate_answer - Generate final answer
    
    Args:
        vector_store: The vector store to use for retrieval
        
    Returns:
        Compiled graph instance
    """
    # Create retriever and tool
    retriever = vector_store.as_retriever(search_kwargs={"k": settings.retriever_k})
    retriever_tool = create_retriever_tool(
        retriever,
        "retrieve_user_provided_docs",
        "Search and return relevant information about the user provided documents"
    )
    
    # Create workflow with RAGState
    workflow = StateGraph(RAGState)
    
    # Define and add the nodes the agent will cycle between
    workflow.add_node("generate_query_or_respond", lambda state: generate_query_or_respond(state, retriever_tool))
    workflow.add_node("retrieve", ToolNode([retriever_tool]))
    # workflow.add_node("evaluate_query_quality", lambda state: evaluate_query_quality(state))
    workflow.add_node("rewrite_question", rewrite_question)
    workflow.add_node("ask_for_feedback", ask_for_feedback)
    workflow.add_node("generate_answer", generate_answer)
    
    # Add edges
    workflow.add_edge(START, "generate_query_or_respond")
    
    # Decide whether to retrieve
    workflow.add_conditional_edges(
        "generate_query_or_respond",
        tools_condition,
        {
            "tools": "retrieve",
            END: END,
        },
    )
    
    # After retrieval, evaluate query quality
    # workflow.add_edge("retrieve", "evaluate_query_quality")
    
    # Route based on query quality evaluation
    workflow.add_conditional_edges(
        "retrieve",
        # assess if the query and docs are clear and relevant
        evaluate_query_quality,
    )
    
    # After rewriting, ask for user feedback
    workflow.add_edge("rewrite_question", "ask_for_feedback")
    
    # End states
    workflow.add_edge("generate_answer", END)
    workflow.add_edge("ask_for_feedback", END)
    
    # Compile the graph
    graph = workflow.compile()
    return graph
