"""
File extraction utilities for different document formats.
Supports CSV, PDF, Word (.docx), and text files.
"""
import csv
import io
import logging
from typing import List, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)


def extract_csv(file_path: str) -> List[Dict[str, Any]]:
    """
    Extract book data from CSV file.
    Expected columns: title, author, genre, description, published_year, etc.
    """
    books = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                book = {
                    "title": row.get("title", row.get("Title", "")),
                    "author": row.get("author", row.get("Author", "")),
                    "genre": row.get("genre", row.get("Genre", row.get("category", ""))),
                    "description": row.get("description", row.get("Description", row.get("summary", ""))),
                    "published_year": _parse_int(row.get("published_year", row.get("Year", row.get("year", "")))),
                    "publisher": row.get("publisher", row.get("Publisher", "")),
                    "language": row.get("language", row.get("Language", "Vietnamese")),
                    "pages": _parse_int(row.get("pages", row.get("Pages", ""))),
                    "isbn": row.get("isbn", row.get("ISBN", "")),
                    "rating": _parse_float(row.get("rating", row.get("Rating", ""))),
                    "price": _parse_float(row.get("price", row.get("Price", ""))),
                    "tags": row.get("tags", row.get("Tags", "")),
                }
                # Only add if title and author exist
                if book["title"] and book["author"]:
                    books.append(book)
        
        logger.info(f"Extracted {len(books)} books from CSV: {file_path}")
    except Exception as e:
        logger.error(f"Failed to extract CSV: {e}")
    
    return books


def extract_csv_from_content(content: str) -> List[Dict[str, Any]]:
    """Extract book data from CSV string content."""
    books = []
    try:
        reader = csv.DictReader(io.StringIO(content))
        for row in reader:
            book = {
                "title": row.get("title", row.get("Title", "")),
                "author": row.get("author", row.get("Author", "")),
                "genre": row.get("genre", row.get("Genre", row.get("category", ""))),
                "description": row.get("description", row.get("Description", row.get("summary", ""))),
                "published_year": _parse_int(row.get("published_year", row.get("Year", ""))),
                "publisher": row.get("publisher", row.get("Publisher", "")),
                "language": row.get("language", row.get("Language", "Vietnamese")),
                "pages": _parse_int(row.get("pages", row.get("Pages", ""))),
                "isbn": row.get("isbn", row.get("ISBN", "")),
                "rating": _parse_float(row.get("rating", row.get("Rating", ""))),
                "price": _parse_float(row.get("price", row.get("Price", ""))),
                "tags": row.get("tags", row.get("Tags", "")),
            }
            if book["title"] and book["author"]:
                books.append(book)
    except Exception as e:
        logger.error(f"Failed to extract CSV content: {e}")
    
    return books


def extract_pdf(file_path: str) -> str:
    """Extract text content from a PDF file."""
    try:
        from PyPDF2 import PdfReader
        
        reader = PdfReader(file_path)
        text_parts = []
        
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
        
        full_text = "\n\n".join(text_parts)
        logger.info(f"Extracted {len(full_text)} chars from PDF: {file_path}")
        return full_text
    except Exception as e:
        logger.error(f"Failed to extract PDF: {e}")
        return ""


def extract_docx(file_path: str) -> str:
    """Extract text content from a Word (.docx) file."""
    try:
        from docx import Document
        
        doc = Document(file_path)
        text_parts = []
        
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)
        
        # Also extract from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    text_parts.append(row_text)
        
        full_text = "\n\n".join(text_parts)
        logger.info(f"Extracted {len(full_text)} chars from DOCX: {file_path}")
        return full_text
    except Exception as e:
        logger.error(f"Failed to extract DOCX: {e}")
        return ""


def extract_text(file_path: str) -> str:
    """Extract text from a plain text file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        logger.info(f"Read {len(text)} chars from text file: {file_path}")
        return text
    except Exception as e:
        logger.error(f"Failed to read text file: {e}")
        return ""


def extract_file(file_path: str) -> Dict[str, Any]:
    """
    Extract content from a file based on its extension.
    
    Returns:
        Dict with keys: 'type' ('books' or 'text'), 'content' (books list or text string)
    """
    path = Path(file_path)
    extension = path.suffix.lower()
    
    if extension == '.csv':
        books = extract_csv(file_path)
        return {"type": "books", "content": books, "filename": path.name}
    
    elif extension == '.pdf':
        text = extract_pdf(file_path)
        return {"type": "text", "content": text, "filename": path.name}
    
    elif extension in ('.docx', '.doc'):
        text = extract_docx(file_path)
        return {"type": "text", "content": text, "filename": path.name}
    
    elif extension in ('.txt', '.md'):
        text = extract_text(file_path)
        return {"type": "text", "content": text, "filename": path.name}
    
    else:
        logger.warning(f"Unsupported file type: {extension}")
        return {"type": "unknown", "content": None, "filename": path.name}


# =============================================================================
# Helper Functions
# =============================================================================

def _parse_int(value) -> int:
    """Safely parse an integer value."""
    if value is None or value == "":
        return None
    try:
        return int(float(str(value).strip()))
    except (ValueError, TypeError):
        return None


def _parse_float(value) -> float:
    """Safely parse a float value."""
    if value is None or value == "":
        return None
    try:
        return float(str(value).strip())
    except (ValueError, TypeError):
        return None
