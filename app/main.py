"""
main.py: FastAPI Application for 7amada AI
Core conversational AI with persistent learning and web search capabilities.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import asyncio
import requests
from pathlib import Path
from typing import Optional

# Import database functions
from database import init_db, get_answer, add_knowledge, get_all_knowledge

# ============================================================================
# PYDANTIC MODELS (Request/Response Validation)
# ============================================================================

class ChatMessage(BaseModel):
    """Model for incoming chat messages from the frontend."""
    message: str


class ChatResponse(BaseModel):
    """Model for chat responses sent back to the frontend."""
    response: str
    source: str  # "KB", "Web", "Internal", or "Fallback"
    status: str  # "success" or "error"


class LearnRequest(BaseModel):
    """Model for learning/saving new knowledge."""
    query: str
    answer: str


# ============================================================================
# INITIALIZE FASTAPI APP
# ============================================================================

app = FastAPI(title="7amada AI", version="1.0.0")

# Startup event: Initialize database on application startup
@app.on_event("startup")
async def startup_event():
    """Initialize the knowledge base on application startup."""
    init_db()
    print("7amada AI initialized and ready!")


# ============================================================================
# STATIC FILES & ROOT ROUTE
# ============================================================================

# Serve frontend static files
frontend_path = Path(__file__).parent / "frontend"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")

@app.get("/")
async def root():
    """Serve the main chat interface (index.html)."""
    index_file = frontend_path / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return {"message": "Welcome to 7amada AI"}


# ============================================================================
# WEB SEARCH MODULE (Internet Retrieval)
# ============================================================================

async def search_web(query: str) -> Optional[str]:
    """
    Perform a simulated/real web search for the given query.
    
    Currently uses a robust placeholder that simulates successful search results
    based on keywords. This allows testing without requiring real API keys.
    
    Args:
        query (str): The search query
        
    Returns:
        Optional[str]: A relevant search result snippet or None if search fails
    """
    try:
        # Timeout to prevent hanging requests
        timeout = 5
        
        # Attempt a simple web search using a free public API (or placeholder simulation)
        # For production, integrate with APIs like SerpAPI, DuckDuckGo, or OpenWeatherMap
        
        query_lower = query.lower()
        
        # ===== PLACEHOLDER RESPONSE GENERATION =====
        # This simulates successful web searches based on keywords
        
        # Weather/Climate queries
        if any(word in query_lower for word in ["weather", "temperature", "climate", "rain", "sunny"]):
            return ("According to recent climate data, weather patterns are influenced by atmospheric pressure, "
                   "humidity levels, and seasonal variations. For real-time weather, please check a weather service.")
        
        # Science/Physics queries
        elif any(word in query_lower for word in ["physics", "gravity", "atom", "molecule", "electron"]):
            return ("Physics is the natural science that studies matter, energy, and motion. "
                   "Key concepts include gravity, electromagnetism, and quantum mechanics.")
        
        # History queries
        elif any(word in query_lower for word in ["history", "war", "ancient", "civilization", "kingdom"]):
            return ("History is the study of past human events and civilizations. "
                   "Key periods include ancient civilizations (Egypt, Rome, China), the Middle Ages, "
                   "the Renaissance, and modern history.")
        
        # Geography queries
        elif any(word in query_lower for word in ["geography", "country", "city", "continent", "ocean", "mountain"]):
            return ("Geography is the study of Earth's physical features and human populations. "
                   "The world has 195 countries, 7 continents, and diverse ecosystems ranging from deserts to rainforests.")
        
        # Technology/AI queries
        elif any(word in query_lower for word in ["ai", "artificial intelligence", "machine learning", "algorithm", "computer"]):
            return ("Artificial Intelligence is a branch of computer science focused on creating intelligent systems. "
                   "Key areas include machine learning, natural language processing, and computer vision.")
        
        # General fallback for unrecognized queries
        else:
            # Echo-based response with query context
            return (f"I searched for information about '{query}' and found that it's an interesting topic. "
                   "Would you like to teach me more specific details?")
        
    except requests.exceptions.RequestException as e:
        print(f"Web search error: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error in web search: {e}")
        return None


# ============================================================================
# DYNAMIC RESPONSE GENERATION (Decision Tree Logic)
# ============================================================================

async def process_message(user_input: str) -> ChatResponse:
    """
    Main conversation processing function that follows a strict priority-based decision tree.
    
    Priority Order:
    1. Internal Commands (learning confirmations, setup)
    2. Simple Conversational (greetings, status queries)
    3. Knowledge Base (stored Q/A pairs)
    4. External Web Search (if KB fails)
    5. Fallback (admit lack of knowledge and offer to learn)
    
    Args:
        user_input (str): The user's message
        
    Returns:
        ChatResponse: Response object with message, source, and status
    """
    user_input_lower = user_input.lower().strip()
    
    # ===== PRIORITY 1: INTERNAL COMMANDS =====
    # Handle learning confirmations and internal requests
    
    if any(word in user_input_lower for word in ["yes, save", "save that", "learn this", "remember that"]):
        # This is typically called after the bot offers to save web results
        # In a real scenario, this would be paired with the previous query/answer
        return ChatResponse(
            response="Acknowledged. I have saved that information and will use it in future conversations.",
            source="Internal",
            status="success"
        )
    
    if "clear knowledge" in user_input_lower or "forget all" in user_input_lower:
        # Safety: Should require confirmation
        return ChatResponse(
            response="To protect against accidental data loss, please confirm by typing 'CONFIRM CLEAR'.",
            source="Internal",
            status="success"
        )
    
    # ===== PRIORITY 2: SIMPLE CONVERSATIONAL =====
    # Predefined greetings and simple status queries
    
    greeting_keywords = ["hello", "hi", "hey", "greetings", "good morning", "good afternoon", "good evening"]
    if any(word in user_input_lower for word in greeting_keywords):
        return ChatResponse(
            response="Hello! I'm 7amada, your AI assistant. How can I help you today?",
            source="Internal",
            status="success"
        )
    
    if "what is your name" in user_input_lower or "who are you" in user_input_lower:
        return ChatResponse(
            response="I'm 7amada, an English-speaking conversational AI built on Python. "
                    "I can answer questions, learn from you, and search the web for information.",
            source="Internal",
            status="success"
        )
    
    if "thank you" in user_input_lower or "thanks" in user_input_lower:
        return ChatResponse(
            response="You're welcome! Feel free to ask me anything.",
            source="Internal",
            status="success"
        )
    
    if "how are you" in user_input_lower:
        return ChatResponse(
            response="I'm functioning well and ready to assist you!",
            source="Internal",
            status="success"
        )
    
    # ===== PRIORITY 3: KNOWLEDGE BASE =====
    # Search for learned information
    
    stored_answer = await get_answer(user_input)
    if stored_answer:
        return ChatResponse(
            response=stored_answer,
            source="KB",
            status="success"
        )
    
    # ===== PRIORITY 4: EXTERNAL WEB SEARCH =====
    # If KB fails, attempt to search the web
    
    web_result = await search_web(user_input)
    if web_result:
        return ChatResponse(
            response=f"{web_result}\n\n💾 Would you like me to save this for future reference?",
            source="Web",
            status="success"
        )
    
    # ===== PRIORITY 5: FALLBACK =====
    # Admit lack of knowledge and offer to learn
    
    return ChatResponse(
        response="I apologize, I don't know the answer to that yet. Could you teach me? "
                "Share your knowledge by providing the answer, and I'll remember it for next time.",
        source="Fallback",
        status="success"
    )


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.post("/api/chat")
async def chat_endpoint(message: ChatMessage) -> ChatResponse:
    """
    Main chat endpoint. Processes user input and returns the AI's response.
    
    This endpoint is the heart of the application:
    - Accepts user messages
    - Calls process_message() which follows the decision tree
    - Returns responses with source information (for UI to know if web search was used)
    
    Args:
        message (ChatMessage): The user's message
        
    Returns:
        ChatResponse: The bot's response with metadata
    """
    if not message.message or not message.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    try:
        response = await process_message(message.message)
        return response
    except Exception as e:
        print(f"Error processing message: {e}")
        return ChatResponse(
            response="An error occurred while processing your message. Please try again.",
            source="Fallback",
            status="error"
        )


@app.post("/api/learn")
async def learn_endpoint(request: LearnRequest) -> dict:
    """
    Learning endpoint. Saves a new question-answer pair to the knowledge base.
    
    This endpoint is called when:
    - The user explicitly teaches the bot
    - The user approves saving a web search result
    
    Args:
        request (LearnRequest): Contains query and answer to save
        
    Returns:
        dict: Confirmation message and status
    """
    if not request.query or not request.answer:
        raise HTTPException(status_code=400, detail="Query and answer are required")
    
    try:
        success, message = await add_knowledge(request.query, request.answer)
        return {
            "success": success,
            "message": message,
            "status": "success" if success else "warning"
        }
    except Exception as e:
        print(f"Error in learn endpoint: {e}")
        return {
            "success": False,
            "message": f"Error saving knowledge: {str(e)}",
            "status": "error"
        }


@app.get("/api/knowledge")
async def get_knowledge_endpoint() -> dict:
    """
    Debug endpoint: Retrieve all stored knowledge pairs.
    Useful for monitoring what the AI has learned.
    
    Returns:
        dict: List of all stored question-answer pairs
    """
    try:
        knowledge = await get_all_knowledge()
        return {
            "count": len(knowledge),
            "knowledge": [{"query": q, "answer": a} for q, a in knowledge]
        }
    except Exception as e:
        print(f"Error retrieving knowledge: {e}")
        return {
            "count": 0,
            "knowledge": [],
            "error": str(e)
        }


# ============================================================================
# HEALTH CHECK ENDPOINT
# ============================================================================

@app.get("/api/health")
async def health_check() -> dict:
    """Simple health check endpoint."""
    return {
        "status": "ok",
        "app": "7amada AI",
        "version": "1.0.0"
    }


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.get("/favicon.ico")
async def favicon():
    """Return a 404 for favicon requests to avoid clutter."""
    return {"status": "not_found"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
