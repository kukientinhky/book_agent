"""
FastAPI application for the Book Education Information Agent.
Provides REST API endpoints for chat, search, health checks, and admin operations.
"""
import json
import logging
import time
from typing import Optional
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse

import config
from agent.agent import chat_stream, book_agent
from agent.models import (
    ChatRequest, SearchRequest, SearchResponse,
    HealthStatus, ErrorResponse
)
from agent.db_utils import (
    init_database, get_book_count, get_all_genres,
    get_all_authors, get_conversation_history, clear_session,
    get_all_books, get_all_sessions
)
from agent.vector_store import get_collection_stats, hybrid_search, vector_search
from ingestion.ingest import ingest_file
from observability.metrics import setup_logging, get_metrics_collector

logger = logging.getLogger(__name__)

# =============================================================================
# App Setup with MCP Server Lifecycle
# =============================================================================


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle — start MCP server, init DB, then serve."""
    setup_logging()
    await init_database()

    # Start the MCP server subprocess and keep it alive for all requests.
    # Pydantic AI agent discovers all 7 MCP tools automatically.
    logger.info("🔌 Starting MCP server connection (stdio transport)...")
    async with book_agent:
        logger.info("✅ MCP server connected! All 7 tools available.")
        logger.info("🚀 Book Education Agent API started!")
        yield
    logger.info("🔌 MCP server connection closed.")


app = FastAPI(
    title="📚 Book Education Information Agent API",
    description="AI-powered book education assistant with RAG, MCP tools, and guardrails",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow the Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[config.FRONTEND_URL, "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =============================================================================
# Chat Endpoints
# =============================================================================

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    """
    Main chat endpoint.

    Always returns an SSE stream from chat_stream with:
    - Guardrail checks
    - Multi-turn context
    - RAG retrieval
    - Tool execution
    """
    return StreamingResponse(
        chat_stream(request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.get("/chat/sessions/{session_id}")
async def get_session_history(session_id: str, limit: int = 20):
    """Get conversation history for a session."""
    history = await get_conversation_history(session_id, limit)
    return {"session_id": session_id, "messages": history, "count": len(history)}


@app.delete("/chat/sessions/{session_id}")
async def delete_session(session_id: str):
    """Clear conversation history for a session."""
    await clear_session(session_id)
    return {"status": "cleared", "session_id": session_id}


@app.get("/chat/sessions")
async def list_sessions(limit: int = 50):
    """Get all chat sessions with activity info."""
    sessions = await get_all_sessions(limit)
    return {"sessions": sessions, "count": len(sessions)}


# =============================================================================
# Search Endpoints
# =============================================================================

@app.post("/search/vector")
async def vector_search_endpoint(request: SearchRequest):
    """Perform vector similarity search on book embeddings."""
    results = vector_search(
        query=request.query,
        limit=request.limit,
        genre_filter=request.genre_filter,
        author_filter=request.author_filter
    )
    return SearchResponse(
        results=results,
        query=request.query,
        search_type="vector",
        total_results=len(results)
    )


@app.post("/search/hybrid")
async def hybrid_search_endpoint(request: SearchRequest):
    """Perform hybrid search (vector + keyword) on books."""
    results = hybrid_search(
        query=request.query,
        limit=request.limit,
        genre_filter=request.genre_filter,
        author_filter=request.author_filter
    )
    return SearchResponse(
        results=results,
        query=request.query,
        search_type="hybrid",
        total_results=len(results)
    )


# =============================================================================
# Data Endpoints
# =============================================================================

@app.get("/books")
async def list_books(limit: int = 50):
    """List all books in the database."""
    books = await get_all_books(limit)
    return {"books": books, "total": len(books)}


@app.get("/genres")
async def list_genres():
    """List all available genres."""
    genres = await get_all_genres()
    return {"genres": genres}


@app.get("/authors")
async def list_authors():
    """List all authors."""
    authors = await get_all_authors()
    return {"authors": authors}


# =============================================================================
# Admin / Upload Endpoints
# =============================================================================

@app.post("/admin/upload")
async def upload_document(
    file: UploadFile = File(...),
    admin_password: str = Form(...)
):
    """
    Admin endpoint to upload documents (CSV, PDF, Word).
    Automatically chunks, embeds, and indexes the content.
    """
    # Verify admin password
    if admin_password != config.ADMIN_PASSWORD:
        raise HTTPException(status_code=403, detail="Invalid admin password")
    
    # Validate file type
    allowed_extensions = {'.csv', '.pdf', '.docx', '.doc', '.txt', '.md'}
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {file_ext}. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Save uploaded file
    upload_path = Path(config.UPLOAD_DIR) / file.filename
    upload_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        content = await file.read()
        with open(upload_path, "wb") as f:
            f.write(content)
        
        # Process the file
        result = ingest_file(str(upload_path))
        
        return {
            "status": "success",
            "filename": file.filename,
            "result": result
        }
    except Exception as e:
        logger.error(f"Upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# Health & Observability Endpoints
# =============================================================================

@app.get("/health")
async def health_check():
    """System health check."""
    try:
        book_count = await get_book_count()
        vector_stats = get_collection_stats()
        
        return HealthStatus(
            status="healthy",
            database=book_count >= 0,
            vector_store=vector_stats.get("total_chunks", 0) >= 0,
            llm_connection=bool(config.OPENROUTER_API_KEY),
        ).model_dump()
    except Exception as e:
        return HealthStatus(
            status="unhealthy",
            database=False,
            vector_store=False,
            llm_connection=False,
        ).model_dump()


@app.get("/metrics")
async def get_metrics():
    """Get performance metrics and observability data."""
    collector = get_metrics_collector()
    return {
        "summary": collector.get_summary(),
        "recent_requests": collector.get_recent_requests(limit=10)
    }


@app.get("/stats")
async def get_stats():
    """Get database and vector store statistics."""
    book_count = await get_book_count()
    vector_stats = get_collection_stats()
    genres = await get_all_genres()
    authors = await get_all_authors()
    
    return {
        "books": book_count,
        "vector_chunks": vector_stats.get("total_chunks", 0),
        "genres": genres,
        "authors": authors,
        "genre_count": len(genres),
        "author_count": len(authors),
    }


# =============================================================================
# Error Handlers
# =============================================================================

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Internal server error",
            error_type=type(exc).__name__,
            details={"message": str(exc)}
        ).model_dump()
    )
