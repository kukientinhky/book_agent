"""
Tests for the ingestion pipeline.
"""
import sys
import os
import tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ingestion.chunker import chunk_text
from ingestion.extract_files import extract_csv_from_content, _parse_int, _parse_float


class TestChunker:
    """Test text chunking."""
    
    def test_basic_chunking(self):
        """Test basic text chunking."""
        text = "This is paragraph one.\n\nThis is paragraph two.\n\nThis is paragraph three."
        chunks = chunk_text(text, chunk_size=50, chunk_overlap=10)
        assert len(chunks) >= 1
        for chunk in chunks:
            assert "content" in chunk
            assert "metadata" in chunk
    
    def test_empty_text(self):
        """Empty text should return no chunks."""
        chunks = chunk_text("", chunk_size=500)
        assert len(chunks) == 0
    
    def test_metadata_preserved(self):
        """Metadata should be attached to each chunk."""
        text = "This is test content for chunking."
        metadata = {"source": "test", "book_id": 1}
        chunks = chunk_text(text, chunk_size=500, metadata=metadata)
        assert len(chunks) >= 1
        assert chunks[0]["metadata"]["source"] == "test"
    
    def test_chunk_index(self):
        """Each chunk should have a chunk_index."""
        text = "A" * 1000 + "\n\n" + "B" * 1000
        chunks = chunk_text(text, chunk_size=200, chunk_overlap=20)
        indices = [c["chunk_index"] for c in chunks]
        assert 0 in indices


class TestCSVExtraction:
    """Test CSV extraction."""
    
    def test_extract_csv_content(self):
        """Test CSV parsing from string content."""
        csv_content = """title,author,genre,description
Truyện Kiều,Nguyễn Du,Literature,A Vietnamese classic
Số Đỏ,Vũ Trọng Phụng,Fiction,A satirical novel"""
        
        books = extract_csv_from_content(csv_content)
        assert len(books) == 2
        assert books[0]["title"] == "Truyện Kiều"
        assert books[0]["author"] == "Nguyễn Du"
    
    def test_empty_csv(self):
        """Empty CSV should return no books."""
        books = extract_csv_from_content("")
        assert len(books) == 0
    
    def test_missing_required_fields(self):
        """Rows without title/author should be skipped."""
        csv_content = """title,author,genre
,Nguyễn Du,Literature
Số Đỏ,,Fiction
Valid Book,Valid Author,Fiction"""
        
        books = extract_csv_from_content(csv_content)
        assert len(books) == 1
        assert books[0]["title"] == "Valid Book"


class TestHelpers:
    """Test helper functions."""
    
    def test_parse_int(self):
        assert _parse_int("123") == 123
        assert _parse_int("") is None
        assert _parse_int(None) is None
        assert _parse_int("abc") is None
        assert _parse_int("12.5") == 12
    
    def test_parse_float(self):
        assert _parse_float("4.5") == 4.5
        assert _parse_float("") is None
        assert _parse_float(None) is None
        assert _parse_float("abc") is None


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
