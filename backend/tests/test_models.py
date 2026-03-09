"""
Tests for data models.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from pydantic import ValidationError
from agent.models import (
    Book, Author, ChatRequest, ChatResponse, SearchRequest,
    ChunkResult, RecommendationRequest, HealthStatus
)


class TestBookModel:
    """Test Book model validation."""
    
    def test_valid_book(self):
        book = Book(
            title="Truyện Kiều",
            author="Nguyễn Du",
            genre="Literature",
            published_year=1820,
            description="A Vietnamese classic poem"
        )
        assert book.title == "Truyện Kiều"
        assert book.language == "Vietnamese"
    
    def test_book_rating_validation(self):
        """Rating must be between 0 and 5."""
        with pytest.raises(ValidationError):
            Book(title="Test", author="Test", genre="Test", rating=6.0)
    
    def test_book_price_validation(self):
        """Price must be non-negative."""
        with pytest.raises(ValidationError):
            Book(title="Test", author="Test", genre="Test", price=-100)


class TestChatRequest:
    """Test ChatRequest model."""
    
    def test_valid_request(self):
        req = ChatRequest(message="Tell me about Vietnamese books")
        assert req.message == "Tell me about Vietnamese books"
        assert req.search_type.value == "hybrid"
    
    def test_empty_message_rejected(self):
        with pytest.raises(ValidationError):
            ChatRequest(message="")


class TestChunkResult:
    """Test ChunkResult model."""
    
    def test_score_clamping(self):
        """Score should be clamped between 0 and 1."""
        chunk = ChunkResult(
            chunk_id="test_1",
            content="test content",
            score=1.5
        )
        assert chunk.score == 1.0
        
        chunk2 = ChunkResult(
            chunk_id="test_2",
            content="test content",
            score=-0.5
        )
        assert chunk2.score == 0.0


class TestSearchRequest:
    """Test SearchRequest model."""
    
    def test_valid_search(self):
        req = SearchRequest(query="Vietnamese novels")
        assert req.limit == 5
        assert req.search_type.value == "hybrid"
    
    def test_limit_bounds(self):
        with pytest.raises(ValidationError):
            SearchRequest(query="test", limit=100)


class TestHealthStatus:
    """Test HealthStatus model."""
    
    def test_healthy_status(self):
        status = HealthStatus(
            status="healthy",
            database=True,
            vector_store=True,
            llm_connection=True
        )
        assert status.status == "healthy"
        assert status.version == "1.0.0"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
