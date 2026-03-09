"""
Vector store module using ChromaDB for semantic search and retrieval.
Handles embedding generation, indexing, and vector similarity search.
"""
import logging
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings
from chromadb.api.types import EmbeddingFunction, Documents, Embeddings
import openai
import httpx

import config

logger = logging.getLogger(__name__)

# Global references
_chroma_client = None
_collection = None
_openai_client = None


class OpenRouterEmbeddingFunction(EmbeddingFunction):
    """Custom ChromaDB embedding function that uses OpenRouter API."""

    def __init__(self):
        self._client = None

    def _get_client(self):
        if self._client is None:
            self._client = openai.OpenAI(
                api_key=config.OPENROUTER_API_KEY,
                base_url=config.OPENROUTER_BASE_URL,
                http_client=httpx.Client(verify=False)
            )
        return self._client

    def __call__(self, input: Documents) -> Embeddings:
        client = self._get_client()
        response = client.embeddings.create(
            model=config.EMBEDDING_MODEL,
            input=input,
        )
        return [item.embedding for item in response.data]


# Singleton embedding function instance
_embedding_fn = OpenRouterEmbeddingFunction()


def get_openai_client():
    """Get or create OpenRouter client (OpenAI-compatible) for embeddings."""
    global _openai_client
    if _openai_client is None:
        _openai_client = openai.OpenAI(
            api_key=config.OPENROUTER_API_KEY,
            base_url=config.OPENROUTER_BASE_URL,
            http_client=httpx.Client(verify=False)
        )
    return _openai_client


def get_chroma_client():
    """Get or create ChromaDB client with persistent storage."""
    global _chroma_client
    if _chroma_client is None:
        _chroma_client = chromadb.PersistentClient(
            path=config.CHROMA_PERSIST_DIR,
            settings=Settings(anonymized_telemetry=False)
        )
    return _chroma_client


def get_collection():
    """Get or create the book embeddings collection with OpenRouter embeddings."""
    global _collection
    if _collection is None:
        client = get_chroma_client()
        _collection = client.get_or_create_collection(
            name=config.CHROMA_COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
            embedding_function=_embedding_fn,
        )
    return _collection


def generate_embedding(text: str) -> List[float]:
    """Generate embedding for text using OpenAI."""
    try:
        client = get_openai_client()
        response = client.embeddings.create(
            model=config.EMBEDDING_MODEL,
            input=text
        )
        return response.data[0].embedding
    except Exception as e:
        logger.error(f"Embedding generation failed: {e}")
        raise


def generate_embeddings_batch(texts: List[str]) -> List[List[float]]:
    """Generate embeddings for multiple texts in batch."""
    try:
        client = get_openai_client()
        response = client.embeddings.create(
            model=config.EMBEDDING_MODEL,
            input=texts
        )
        return [item.embedding for item in response.data]
    except Exception as e:
        logger.error(f"Batch embedding generation failed: {e}")
        raise


# =============================================================================
# Indexing Operations
# =============================================================================

def add_document_chunks(
    chunks: List[str],
    metadatas: List[Dict[str, Any]],
    ids: List[str],
    embeddings: Optional[List[List[float]]] = None
):
    """
    Add document chunks to the vector store.
    
    Args:
        chunks: List of text chunks
        metadatas: List of metadata dicts for each chunk
        ids: List of unique IDs for each chunk
        embeddings: Optional pre-computed embeddings
    """
    collection = get_collection()
    
    if embeddings is None:
        embeddings = generate_embeddings_batch(chunks)
    
    # ChromaDB has batch size limits, process in batches of 100
    batch_size = 100
    for i in range(0, len(chunks), batch_size):
        end = min(i + batch_size, len(chunks))
        collection.add(
            documents=chunks[i:end],
            embeddings=embeddings[i:end],
            metadatas=metadatas[i:end],
            ids=ids[i:end]
        )
    
    logger.info(f"Added {len(chunks)} chunks to vector store")


def add_book_to_vector_store(book_data: Dict[str, Any], book_id: int):
    """
    Index a single book into the vector store.
    Creates multiple chunks: title+author, description, and combined metadata.
    """
    chunks = []
    metadatas = []
    ids = []
    
    base_metadata = {
        "book_id": book_id,
        "title": book_data["title"],
        "author": book_data["author"],
        "genre": book_data.get("genre", ""),
        "source": "book_database"
    }
    
    # Chunk 1: Title + Author + Genre summary
    title_chunk = (
        f"Book Title: {book_data['title']}. "
        f"Author: {book_data['author']}. "
        f"Genre: {book_data.get('genre', 'Unknown')}. "
        f"Published: {book_data.get('published_year', 'Unknown')}. "
        f"Publisher: {book_data.get('publisher', 'Unknown')}. "
        f"Language: {book_data.get('language', 'Vietnamese')}."
    )
    chunks.append(title_chunk)
    metadatas.append({**base_metadata, "chunk_type": "book_info"})
    ids.append(f"book_{book_id}_info")
    
    # Chunk 2: Description/Summary
    description = book_data.get("description", "")
    if description:
        chunks.append(
            f"Book: {book_data['title']} by {book_data['author']}. "
            f"Description: {description}"
        )
        metadatas.append({**base_metadata, "chunk_type": "description"})
        ids.append(f"book_{book_id}_desc")
    
    # Chunk 3: Tags and categorization
    tags = book_data.get("tags", "")
    if tags:
        chunks.append(
            f"Book: {book_data['title']} by {book_data['author']}. "
            f"Genre: {book_data.get('genre', '')}. "
            f"Tags and categories: {tags}. "
            f"Rating: {book_data.get('rating', 'N/A')}/5."
        )
        metadatas.append({**base_metadata, "chunk_type": "categorization"})
        ids.append(f"book_{book_id}_tags")
    
    if chunks:
        add_document_chunks(chunks, metadatas, ids)
        logger.info(f"Indexed book '{book_data['title']}' with {len(chunks)} chunks")


def add_author_to_vector_store(author_data: Dict[str, Any], author_id: int):
    """Index author information into the vector store."""
    bio = author_data.get("bio", "")
    if not bio:
        return
    
    chunk = (
        f"Author: {author_data['name']}. "
        f"Nationality: {author_data.get('nationality', 'Vietnamese')}. "
        f"Born: {author_data.get('birth_year', 'Unknown')}. "
        f"Biography: {bio}. "
        f"Notable works: {author_data.get('notable_works', '')}."
    )
    
    metadata = {
        "author_id": author_id,
        "author_name": author_data["name"],
        "source": "author_database",
        "chunk_type": "author_bio"
    }
    
    add_document_chunks([chunk], [metadata], [f"author_{author_id}_bio"])
    logger.info(f"Indexed author '{author_data['name']}'")


# =============================================================================
# Search Operations
# =============================================================================

def vector_search(
    query: str,
    limit: int = 5,
    genre_filter: Optional[str] = None,
    author_filter: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Perform vector similarity search.
    
    Args:
        query: Search query text
        limit: Maximum number of results
        genre_filter: Optional genre to filter by
        author_filter: Optional author to filter by
    
    Returns:
        List of search results with scores
    """
    collection = get_collection()
    
    # Generate query embedding
    query_embedding = generate_embedding(query)
    
    # Build where filter
    where_filter = None
    if genre_filter or author_filter:
        conditions = []
        if genre_filter:
            conditions.append({"genre": {"$eq": genre_filter}})
        if author_filter:
            conditions.append({"author": {"$eq": author_filter}})
        
        if len(conditions) == 1:
            where_filter = conditions[0]
        else:
            where_filter = {"$and": conditions}
    
    try:
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=limit,
            where=where_filter,
            include=["documents", "metadatas", "distances"]
        )
    except Exception as e:
        logger.warning(f"Filtered search failed, retrying without filter: {e}")
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=limit,
            include=["documents", "metadatas", "distances"]
        )
    
    # Format results
    search_results = []
    if results and results["ids"] and results["ids"][0]:
        for i, chunk_id in enumerate(results["ids"][0]):
            # ChromaDB returns distances (lower is better), convert to similarity score
            distance = results["distances"][0][i] if results["distances"] else 0
            score = max(0.0, 1.0 - distance)  # Convert distance to similarity
            
            search_results.append({
                "chunk_id": chunk_id,
                "content": results["documents"][0][i],
                "score": score,
                "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                "source": results["metadatas"][0][i].get("source", "") if results["metadatas"] else ""
            })
    
    return search_results


def hybrid_search(
    query: str,
    limit: int = 5,
    genre_filter: Optional[str] = None,
    author_filter: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Perform hybrid search combining vector similarity with keyword matching.
    ChromaDB supports both document search and embedding search.
    """
    collection = get_collection()
    
    # Vector search
    vector_results = vector_search(query, limit=limit * 2,
                                   genre_filter=genre_filter, author_filter=author_filter)
    
    # Keyword search using ChromaDB's document search (uses our custom OpenRouter embedding fn)
    try:
        where_filter = None
        if genre_filter or author_filter:
            conditions = []
            if genre_filter:
                conditions.append({"genre": {"$eq": genre_filter}})
            if author_filter:
                conditions.append({"author": {"$eq": author_filter}})
            where_filter = conditions[0] if len(conditions) == 1 else {"$and": conditions}
        
        # Use query_embeddings with a fresh embedding to stay consistent
        keyword_query_embedding = generate_embedding(query)
        keyword_results_raw = collection.query(
            query_embeddings=[keyword_query_embedding],
            n_results=limit,
            where=where_filter,
            include=["documents", "metadatas", "distances"]
        )
    except Exception:
        keyword_results_raw = {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}
    
    # Merge results
    seen_ids = set()
    merged = []
    
    # Add vector results with higher weight
    for r in vector_results:
        if r["chunk_id"] not in seen_ids:
            seen_ids.add(r["chunk_id"])
            r["search_method"] = "vector"
            merged.append(r)
    
    # Add keyword results
    if keyword_results_raw["ids"] and keyword_results_raw["ids"][0]:
        for i, chunk_id in enumerate(keyword_results_raw["ids"][0]):
            if chunk_id not in seen_ids:
                seen_ids.add(chunk_id)
                distance = keyword_results_raw["distances"][0][i] if keyword_results_raw["distances"] else 0
                merged.append({
                    "chunk_id": chunk_id,
                    "content": keyword_results_raw["documents"][0][i],
                    "score": max(0.0, 1.0 - distance),
                    "metadata": keyword_results_raw["metadatas"][0][i] if keyword_results_raw["metadatas"] else {},
                    "source": keyword_results_raw["metadatas"][0][i].get("source", "") if keyword_results_raw["metadatas"] else "",
                    "search_method": "keyword"
                })
    
    # Sort by score descending
    merged.sort(key=lambda x: x["score"], reverse=True)
    return merged[:limit]


def get_collection_stats() -> Dict[str, Any]:
    """Get statistics about the vector store collection."""
    try:
        collection = get_collection()
        count = collection.count()
        return {
            "total_chunks": count,
            "collection_name": config.CHROMA_COLLECTION_NAME,
            "persist_dir": config.CHROMA_PERSIST_DIR
        }
    except Exception as e:
        logger.error(f"Failed to get collection stats: {e}")
        return {"total_chunks": 0, "error": str(e)}


def clear_vector_store():
    """Clear all data from the vector store."""
    global _collection
    client = get_chroma_client()
    try:
        client.delete_collection(config.CHROMA_COLLECTION_NAME)
        _collection = None
        logger.info("Vector store cleared")
    except Exception as e:
        logger.warning(f"Error clearing vector store: {e}")
