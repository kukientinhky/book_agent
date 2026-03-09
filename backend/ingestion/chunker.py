"""
Document chunking utilities for RAG ingestion.
Supports intelligent chunking with overlap for better retrieval.
"""
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


def chunk_text(
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 50,
    metadata: Dict[str, Any] = None
) -> List[Dict[str, Any]]:
    """
    Split text into overlapping chunks for embedding.
    
    Args:
        text: Text to chunk
        chunk_size: Maximum chunk size in characters
        chunk_overlap: Number of overlapping characters between chunks
        metadata: Base metadata to attach to each chunk
    
    Returns:
        List of chunk dicts with content and metadata
    """
    if not text or not text.strip():
        return []
    
    if metadata is None:
        metadata = {}
    
    # Split by paragraphs first, then by sentences if needed
    paragraphs = text.split('\n\n')
    
    chunks = []
    current_chunk = ""
    chunk_index = 0
    
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        
        # If adding this paragraph exceeds chunk_size, save current and start new
        if len(current_chunk) + len(para) + 1 > chunk_size and current_chunk:
            chunks.append({
                "content": current_chunk.strip(),
                "metadata": {**metadata, "chunk_index": chunk_index},
                "chunk_index": chunk_index
            })
            chunk_index += 1
            
            # Apply overlap - keep the last portion of the previous chunk
            if chunk_overlap > 0 and len(current_chunk) > chunk_overlap:
                current_chunk = current_chunk[-chunk_overlap:] + " " + para
            else:
                current_chunk = para
        else:
            current_chunk = current_chunk + "\n\n" + para if current_chunk else para
    
    # Don't forget the last chunk
    if current_chunk.strip():
        chunks.append({
            "content": current_chunk.strip(),
            "metadata": {**metadata, "chunk_index": chunk_index},
            "chunk_index": chunk_index
        })
    
    # Handle case where a single paragraph is longer than chunk_size
    final_chunks = []
    for chunk in chunks:
        content = chunk["content"]
        if len(content) > chunk_size * 1.5:
            # Split long chunks by sentences
            sub_chunks = _split_by_sentences(content, chunk_size, chunk_overlap)
            for i, sub in enumerate(sub_chunks):
                final_chunks.append({
                    "content": sub,
                    "metadata": {**chunk["metadata"], "sub_chunk": i},
                    "chunk_index": chunk["chunk_index"]
                })
        else:
            final_chunks.append(chunk)
    
    logger.info(f"Created {len(final_chunks)} chunks from text ({len(text)} chars)")
    return final_chunks


def _split_by_sentences(text: str, chunk_size: int, overlap: int) -> List[str]:
    """Split text by sentence boundaries."""
    import re
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    chunks = []
    current = ""
    
    for sentence in sentences:
        if len(current) + len(sentence) + 1 > chunk_size and current:
            chunks.append(current.strip())
            if overlap > 0 and len(current) > overlap:
                current = current[-overlap:] + " " + sentence
            else:
                current = sentence
        else:
            current = current + " " + sentence if current else sentence
    
    if current.strip():
        chunks.append(current.strip())
    
    return chunks
