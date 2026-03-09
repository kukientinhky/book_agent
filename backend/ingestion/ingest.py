"""
Main ingestion pipeline for processing documents and loading them into
the database and vector store.
"""
import time
import logging
from typing import List, Dict, Any
from pathlib import Path

from ingestion.extract_files import extract_file, extract_csv
from ingestion.chunker import chunk_text
from agent.db_utils import insert_book_sync, insert_author_sync, init_database_sync
from agent.vector_store import add_book_to_vector_store, add_document_chunks

logger = logging.getLogger(__name__)


def ingest_file(file_path: str) -> Dict[str, Any]:
    """
    Process a single file: extract content, chunk it, store in DB and vector store.
    
    Args:
        file_path: Path to the file to ingest
    
    Returns:
        Ingestion result with stats
    """
    start_time = time.time()
    result = {
        "filename": Path(file_path).name,
        "books_added": 0,
        "chunks_created": 0,
        "errors": [],
        "processing_time_ms": 0
    }
    
    try:
        # Ensure database is initialized
        init_database_sync()
        
        # Extract content based on file type
        extracted = extract_file(file_path)
        
        if extracted["type"] == "books":
            # CSV file with structured book data
            books = extracted["content"]
            for book_data in books:
                try:
                    # Insert into database
                    book_id = insert_book_sync(book_data)
                    
                    # Index into vector store
                    add_book_to_vector_store(book_data, book_id)
                    
                    # Insert author if we have info
                    if book_data.get("author"):
                        insert_author_sync({
                            "name": book_data["author"],
                            "bio": "",
                            "nationality": "Vietnamese"
                        })
                    
                    result["books_added"] += 1
                    result["chunks_created"] += 3  # Approximately 3 chunks per book
                    
                except Exception as e:
                    error_msg = f"Error ingesting book '{book_data.get('title', 'unknown')}': {e}"
                    logger.error(error_msg)
                    result["errors"].append(error_msg)
        
        elif extracted["type"] == "text":
            # PDF, DOCX, or text file - chunk and index
            text_content = extracted["content"]
            if text_content:
                chunks = chunk_text(
                    text_content,
                    chunk_size=500,
                    chunk_overlap=50,
                    metadata={"source": extracted["filename"], "type": "uploaded_document"}
                )
                
                if chunks:
                    chunk_texts = [c["content"] for c in chunks]
                    chunk_metadatas = [c["metadata"] for c in chunks]
                    chunk_ids = [
                        f"doc_{Path(file_path).stem}_{i}" for i in range(len(chunks))
                    ]
                    
                    add_document_chunks(chunk_texts, chunk_metadatas, chunk_ids)
                    result["chunks_created"] = len(chunks)
                
                # Also create a book record from the text file
                try:
                    file_stem = Path(file_path).stem
                    # Try to extract title and author from "Title - Author" pattern
                    if " - " in file_stem:
                        parts = file_stem.split(" - ", 1)
                        title = parts[0].strip().strip('_""\u201c\u201d')
                        author = parts[1].strip()
                    else:
                        title = file_stem.strip('_""\u201c\u201d')
                        author = "Unknown"
                    
                    # Use first 500 chars as description
                    description = text_content[:500].strip()
                    if len(text_content) > 500:
                        description += "..."
                    
                    book_data = {
                        "title": title,
                        "author": author,
                        "genre": "Uploaded",
                        "description": description,
                        "language": "Vietnamese",
                        "publisher": "",
                        "published_year": None,
                    }
                    
                    book_id = insert_book_sync(book_data)
                    result["books_added"] += 1
                    logger.info(f"Created book record for text file: '{title}' by {author}")
                    
                    # Also insert author if known
                    if author and author != "Unknown":
                        insert_author_sync({
                            "name": author,
                            "bio": "",
                            "nationality": "Vietnamese"
                        })
                except Exception as e:
                    logger.warning(f"Failed to create book record from text file: {e}")
            else:
                result["errors"].append("No text content extracted from file")
        
        else:
            result["errors"].append(f"Unsupported file type: {Path(file_path).suffix}")
    
    except Exception as e:
        error_msg = f"Ingestion failed: {e}"
        logger.error(error_msg)
        result["errors"].append(error_msg)
    
    result["processing_time_ms"] = round((time.time() - start_time) * 1000, 2)
    logger.info(
        f"Ingestion complete: {result['filename']} - "
        f"{result['books_added']} books, {result['chunks_created']} chunks, "
        f"{len(result['errors'])} errors in {result['processing_time_ms']}ms"
    )
    
    return result


def ingest_books_data(books: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Directly ingest a list of book dictionaries.
    Used for loading the sample dataset.
    """
    start_time = time.time()
    result = {
        "books_added": 0,
        "chunks_created": 0,
        "errors": []
    }
    
    init_database_sync()
    
    for book_data in books:
        try:
            book_id = insert_book_sync(book_data)
            add_book_to_vector_store(book_data, book_id)
            
            if book_data.get("author"):
                insert_author_sync({
                    "name": book_data["author"],
                    "bio": book_data.get("author_bio", ""),
                    "nationality": book_data.get("author_nationality", "Vietnamese"),
                    "birth_year": book_data.get("author_birth_year"),
                    "notable_works": book_data.get("author_notable_works", ""),
                })
            
            result["books_added"] += 1
            result["chunks_created"] += 3
            
        except Exception as e:
            error_msg = f"Error ingesting '{book_data.get('title', 'unknown')}': {e}"
            logger.error(error_msg)
            result["errors"].append(error_msg)
    
    result["processing_time_ms"] = round((time.time() - start_time) * 1000, 2)
    logger.info(f"Batch ingestion: {result['books_added']} books added")
    return result
