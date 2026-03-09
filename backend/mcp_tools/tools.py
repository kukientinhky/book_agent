"""
MCP (Model Context Protocol) Tools for the Book Education Information Agent.
Provides structured querying and retrieval tools for the AI agent.

Tools implemented:
1. search_books - Search books by query (title, author, genre, keywords)
2. get_book_details - Get detailed book information by ID
3. recommend_books - Get personalized book recommendations
4. search_by_genre - Browse books by genre
5. search_by_author - Find books by author
6. summarize_book - AI-powered book summarization using Chain of Density
"""
import re
import logging
import time
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

import openai
import config

logger = logging.getLogger(__name__)

# =============================================================================
# Vietnamese → English genre mapping
# =============================================================================
_VIETNAMESE_GENRE_MAP: dict[str, str] = {
    "tiểu thuyết": "Fiction", "truyện": "Fiction", "văn xuôi": "Fiction",
    "thơ": "Poetry", "thơ ca": "Poetry", "thơ văn": "Poetry",
    "thiếu nhi": "Children", "trẻ em": "Children",
    "văn học": "Literature", "văn học cổ điển": "Literature", "cổ điển": "Literature",
}


def _normalize_genre(genre: str) -> str:
    """Map Vietnamese genre name to English (stored in DB)."""
    if not genre:
        return genre
    return _VIETNAMESE_GENRE_MAP.get(genre.strip().lower(), genre)


# =============================================================================
# Tool Input Models (with validation)
# =============================================================================

class SearchBooksInput(BaseModel):
    """Input for searching books."""
    query: str = Field(..., description="Search query - can be title, author, genre, or keywords",
                       min_length=1, max_length=500)
    limit: int = Field(default=5, ge=1, le=20, description="Maximum number of results")
    genre_filter: Optional[str] = Field(None, description="Filter by genre")
    author_filter: Optional[str] = Field(None, description="Filter by author")
    search_type: str = Field(default="hybrid", description="Search type: 'vector', 'keyword', or 'hybrid'")


class GetBookDetailsInput(BaseModel):
    """Input for getting book details."""
    book_id: int = Field(..., description="The ID of the book to retrieve", ge=1)


class RecommendBooksInput(BaseModel):
    """Input for book recommendations."""
    preferences: str = Field(..., description="Description of user's reading preferences",
                            min_length=3, max_length=1000)
    genre: Optional[str] = Field(None, description="Preferred genre")
    limit: int = Field(default=3, ge=1, le=10, description="Number of recommendations")


class SearchByGenreInput(BaseModel):
    """Input for genre-based search."""
    genre: str = Field(..., description="Genre to search for", min_length=1)
    limit: int = Field(default=5, ge=1, le=20)


class SearchByAuthorInput(BaseModel):
    """Input for author-based search."""
    author: str = Field(..., description="Author name to search for", min_length=1)
    limit: int = Field(default=5, ge=1, le=20)


class SummarizeBookInput(BaseModel):
    """Input for AI-powered book summarization."""
    book_id: int = Field(..., description="The ID of the book to summarize", ge=1)


class GetAuthorDetailsInput(BaseModel):
    """Input for getting author biographical details."""
    author_name: str = Field(..., description="The name of the author to look up", min_length=1, max_length=200)


# =============================================================================
# Tool Implementations
# =============================================================================

async def search_books_tool(input_data: SearchBooksInput) -> List[Dict[str, Any]]:
    """
    Search for books using vector similarity and/or keyword matching.
    This is the primary search tool combining RAG vector search with database queries.
    """
    from agent.vector_store import vector_search, hybrid_search
    from agent.db_utils import search_books_db

    t0 = time.perf_counter()
    logger.info(
        f"[MCP_TOOL] search_books  query={input_data.query!r}  "
        f"type={input_data.search_type}  limit={input_data.limit}  "
        f"genre={input_data.genre_filter}  author={input_data.author_filter}"
    )

    try:
        # Normalize Vietnamese genre names to English (as stored in DB)
        genre_filter = _normalize_genre(input_data.genre_filter or "") or None

        if input_data.search_type == "vector":
            # Pure vector search
            vector_results = vector_search(
                query=input_data.query,
                limit=input_data.limit,
                genre_filter=genre_filter,
                author_filter=input_data.author_filter
            )
            # Filter out author bio chunks; return only book metadata fields
            results = [
                {
                    "chunk_id": r["chunk_id"],
                    "content": r["content"],
                    "score": r["score"],
                    "metadata": {
                        "book_id": r.get("metadata", {}).get("book_id"),
                        "title": r.get("metadata", {}).get("title", ""),
                        "author": r.get("metadata", {}).get("author", ""),
                        "genre": r.get("metadata", {}).get("genre", ""),
                        "rating": r.get("metadata", {}).get("rating"),
                        "published_year": r.get("metadata", {}).get("published_year"),
                    },
                    "source": r.get("source", "vector")
                }
                for r in vector_results
                if r.get("metadata", {}).get("chunk_type") != "author_bio"
                and r.get("metadata", {}).get("source") != "author_database"
            ]

        elif input_data.search_type == "keyword":
            # Pure database keyword search
            db_results = await search_books_db(
                query=input_data.query,
                genre=genre_filter,
                author=input_data.author_filter,
                limit=input_data.limit
            )
            results = [
                {
                    "chunk_id": f"db_{r['id']}",
                    "content": f"Book: {r['title']} by {r['author']}. {r.get('description', '')}",
                    "score": 1.0,
                    "metadata": {
                        "book_id": r.get("id"),
                        "title": r.get("title", ""),
                        "author": r.get("author", ""),
                        "genre": r.get("genre", ""),
                        "rating": r.get("rating"),
                        "published_year": r.get("published_year"),
                    },
                    "source": "database"
                }
                for r in db_results
            ]

        else:
            # Hybrid search (default)
            hybrid_results = hybrid_search(
                query=input_data.query,
                limit=input_data.limit,
                genre_filter=genre_filter,
                author_filter=input_data.author_filter
            )
            # Filter out author bio chunks; keep only book metadata fields
            results = [
                {
                    "chunk_id": r["chunk_id"],
                    "content": r["content"],
                    "score": r["score"],
                    "metadata": {
                        "book_id": r.get("metadata", {}).get("book_id"),
                        "title": r.get("metadata", {}).get("title", ""),
                        "author": r.get("metadata", {}).get("author", ""),
                        "genre": r.get("metadata", {}).get("genre", ""),
                        "rating": r.get("metadata", {}).get("rating"),
                        "published_year": r.get("metadata", {}).get("published_year"),
                    },
                    "source": r.get("source", "hybrid")
                }
                for r in hybrid_results
                if r.get("metadata", {}).get("chunk_type") != "author_bio"
                and r.get("metadata", {}).get("source") != "author_database"
            ]

            # Also check database for exact matches
            db_results = await search_books_db(
                query=input_data.query,
                genre=genre_filter,
                author=input_data.author_filter,
                limit=input_data.limit
            )

            # Merge DB results that aren't already in vector results
            existing_book_ids = {
                r.get("metadata", {}).get("book_id") 
                for r in results 
                if r.get("metadata", {}).get("book_id")
            }
            
            for r in db_results:
                if r["id"] not in existing_book_ids:
                    results.append({
                        "chunk_id": f"db_{r['id']}",
                        "content": f"Book: {r['title']} by {r['author']}. Genre: {r.get('genre', '')}. {r.get('description', '')}",
                        "score": 0.8,
                        "metadata": {
                            "book_id": r.get("id"),
                            "title": r.get("title", ""),
                            "author": r.get("author", ""),
                            "genre": r.get("genre", ""),
                            "rating": r.get("rating"),
                            "published_year": r.get("published_year"),
                        },
                        "source": "database"
                    })

        logger.info(f"Search '{input_data.query}' returned {len(results)} results")
        elapsed = (time.perf_counter() - t0) * 1000
        logger.info(f"[MCP_TOOL] search_books  OK  results={len(results[:input_data.limit])}  duration={elapsed:.1f}ms")

        # DEBUG LOG
        import json
        with open("tool_debug.jsonl", "a", encoding="utf-8") as _f:
            _f.write(json.dumps({
                "query": input_data.query,
                "type": input_data.search_type,
                "db_results": [r.get('title') for r in (db_results if 'db_results' in locals() else [])],
                "final_results": [r.get('metadata', {}).get('title') for r in results]
            }, ensure_ascii=False) + "\n")

        return results[:input_data.limit]

    except Exception as e:
        elapsed = (time.perf_counter() - t0) * 1000
        logger.error(f"[MCP_TOOL] search_books  ERROR  duration={elapsed:.1f}ms  error={e}")
        return []


async def get_book_details_tool(input_data: GetBookDetailsInput) -> Optional[Dict[str, Any]]:
    """
    Retrieve detailed information about a specific book by its ID.
    Returns complete book data. The 'author' field is the author's name string only
    (no biography details). Use get_author_details for author info.
    """
    from agent.db_utils import get_book_by_id

    t0 = time.perf_counter()
    logger.info(f"[MCP_TOOL] get_book_details  book_id={input_data.book_id}")

    try:
        book = await get_book_by_id(input_data.book_id)
        if not book:
            elapsed = (time.perf_counter() - t0) * 1000
            logger.warning(f"[MCP_TOOL] get_book_details  NOT_FOUND  book_id={input_data.book_id}  duration={elapsed:.1f}ms")
            return None

        logger.info(f"Retrieved details for book ID {input_data.book_id}: {book['title']}")
        elapsed = (time.perf_counter() - t0) * 1000
        logger.info(f"[MCP_TOOL] get_book_details  OK  book={book['title']!r}  duration={elapsed:.1f}ms")
        return book

    except Exception as e:
        elapsed = (time.perf_counter() - t0) * 1000
        logger.error(f"[MCP_TOOL] get_book_details  ERROR  book_id={input_data.book_id}  duration={elapsed:.1f}ms  error={e}")
        return None


async def recommend_books_tool(input_data: RecommendBooksInput) -> List[Dict[str, Any]]:
    """
    Recommend books based on user preferences.
    Uses vector search to find semantically similar books to the user's description.
    """
    from agent.vector_store import vector_search
    from agent.db_utils import get_books_by_genre

    t0 = time.perf_counter()
    logger.info(
        f"[MCP_TOOL] recommend_books  preferences={input_data.preferences!r}  "
        f"genre={input_data.genre}  limit={input_data.limit}"
    )

    try:
        results = []

        # Use vector search with preference description
        search_query = input_data.preferences
        if input_data.genre:
            search_query += f" genre: {input_data.genre}"

        vector_results = vector_search(
            query=search_query,
            limit=input_data.limit * 2,  # Get extra for filtering
            genre_filter=input_data.genre
        )

        # Deduplicate by book_id
        seen_book_ids = set()
        for r in vector_results:
            book_id = r.get("metadata", {}).get("book_id")
            if book_id and book_id not in seen_book_ids:
                seen_book_ids.add(book_id)
                results.append({
                    "content": r["content"],
                    "score": r["score"],
                    "metadata": r.get("metadata", {}),
                    "recommendation_reason": f"Matches your preference for: {input_data.preferences}"
                })

        # If we have genre preference but few results, supplement from DB
        if input_data.genre and len(results) < input_data.limit:
            genre_books = await get_books_by_genre(input_data.genre, limit=input_data.limit)
            for book in genre_books:
                if book["id"] not in seen_book_ids:
                    seen_book_ids.add(book["id"])
                    results.append({
                        "content": f"Book: {book['title']} by {book['author']}. {book.get('description', '')}",
                        "score": 0.6,
                        "metadata": book,
                        "recommendation_reason": f"Popular book in the {input_data.genre} genre"
                    })

        logger.info(f"Generated {len(results)} recommendations for: {input_data.preferences}")
        elapsed = (time.perf_counter() - t0) * 1000
        logger.info(f"[MCP_TOOL] recommend_books  OK  results={len(results[:input_data.limit])}  duration={elapsed:.1f}ms")
        return results[:input_data.limit]

    except Exception as e:
        elapsed = (time.perf_counter() - t0) * 1000
        logger.error(f"[MCP_TOOL] recommend_books  ERROR  duration={elapsed:.1f}ms  error={e}")
        return []


async def search_by_genre_tool(input_data: SearchByGenreInput) -> List[Dict[str, Any]]:
    """
    Browse and search books by genre category.
    """
    from agent.db_utils import get_books_by_genre

    t0 = time.perf_counter()
    genre = _normalize_genre(input_data.genre)
    logger.info(f"[MCP_TOOL] search_by_genre  genre={genre!r}  (original={input_data.genre!r})  limit={input_data.limit}")

    try:
        books = await get_books_by_genre(genre, limit=input_data.limit)
        # Return only book-relevant fields (author = name only)
        slim = [
            {
                "id": b.get("id"), "title": b.get("title", ""),
                "author": b.get("author", ""), "genre": b.get("genre", ""),
                "published_year": b.get("published_year"), "rating": b.get("rating"),
            }
            for b in books
        ]
        elapsed = (time.perf_counter() - t0) * 1000
        logger.info(f"[MCP_TOOL] search_by_genre  OK  genre={genre!r}  results={len(slim)}  duration={elapsed:.1f}ms")
        return slim

    except Exception as e:
        elapsed = (time.perf_counter() - t0) * 1000
        logger.error(f"[MCP_TOOL] search_by_genre  ERROR  genre={genre!r}  duration={elapsed:.1f}ms  error={e}")
        return []


async def search_by_author_tool(input_data: SearchByAuthorInput) -> List[Dict[str, Any]]:
    """
    Find all books by a specific author.
    Returns only the list of books — use get_author_details for author biography.
    """
    from agent.db_utils import get_books_by_author

    t0 = time.perf_counter()
    logger.info(f"[MCP_TOOL] search_by_author  author={input_data.author!r}  limit={input_data.limit}")

    try:
        books = await get_books_by_author(input_data.author, limit=input_data.limit)

        # Return only book-relevant fields (author = name only, no description/publisher)
        slim = [
            {
                "id": b.get("id"), "title": b.get("title", ""),
                "author": b.get("author", ""), "genre": b.get("genre", ""),
                "published_year": b.get("published_year"), "rating": b.get("rating"),
            }
            for b in books
        ]

        elapsed = (time.perf_counter() - t0) * 1000
        logger.info(
            f"[MCP_TOOL] search_by_author  OK  author={input_data.author!r}  "
            f"books_found={len(slim)}  duration={elapsed:.1f}ms"
        )
        return slim

    except Exception as e:
        elapsed = (time.perf_counter() - t0) * 1000
        logger.error(f"[MCP_TOOL] search_by_author  ERROR  author={input_data.author!r}  duration={elapsed:.1f}ms  error={e}")
        return []


async def get_author_details_tool(input_data: GetAuthorDetailsInput) -> Optional[Dict[str, Any]]:
    """
    Get biographical information about a specific author.
    Returns author details AND a 'famous_books' field: a list of book titles (names only,
    no book details). Use search_by_author to get full book list for an author.
    """
    from agent.db_utils import get_author_info, get_books_by_author

    t0 = time.perf_counter()
    logger.info(f"[MCP_TOOL] get_author_details  author_name={input_data.author_name!r}")

    try:
        author_info = await get_author_info(input_data.author_name)
        if not author_info:
            elapsed = (time.perf_counter() - t0) * 1000
            logger.warning(
                f"[MCP_TOOL] get_author_details  NOT_FOUND  author={input_data.author_name!r}  "
                f"duration={elapsed:.1f}ms"
            )
            return None

        # Add famous_books: only book titles, no book details
        books_by_author = await get_books_by_author(input_data.author_name, limit=20)
        famous_books = [b["title"] for b in books_by_author]

        result = {
            "name": author_info.get("name", ""),
            "bio": author_info.get("bio", ""),
            "nationality": author_info.get("nationality", ""),
            "birth_year": author_info.get("birth_year"),
            "notable_works": author_info.get("notable_works", ""),
            "famous_books": famous_books,
        }

        elapsed = (time.perf_counter() - t0) * 1000
        logger.info(
            f"[MCP_TOOL] get_author_details  OK  author={input_data.author_name!r}  "
            f"famous_books={len(famous_books)}  duration={elapsed:.1f}ms"
        )
        return result

    except Exception as e:
        elapsed = (time.perf_counter() - t0) * 1000
        logger.error(
            f"[MCP_TOOL] get_author_details  ERROR  author={input_data.author_name!r}  "
            f"duration={elapsed:.1f}ms  error={e}"
        )
        return None


# =============================================================================
# AI-Powered Book Summarization (Chain of Density)
# =============================================================================

_summary_client = None


def _get_summary_client():
    """Get or create a dedicated OpenAI client for summarization."""
    global _summary_client
    if _summary_client is None:
        _summary_client = openai.OpenAI(
            api_key=config.OPENROUTER_API_KEY,
            base_url=config.OPENROUTER_BASE_URL,
        )
    return _summary_client


# Chain of Density system prompt — maximizes information density
_SUMMARIZATION_SYSTEM_PROMPT = """You are a Vietnamese literature expert and master summarizer.
Your mission is to produce a rich, highly informative summary of the given book using the
'Chain of Density' technique.

<methodology>
Your goal is to maximize the information-to-word ratio.
Do NOT use filler phrases like "This book is about..." or "The story tells..."
Every sentence must carry specific, valuable information: character names, plot events,
historical context, thematic significance, literary techniques, and cultural impact.
</methodology>

<workflow>
Before writing the final summary, open a <thinking> tag to:
1. Identify the 5-7 most important entities/facts from the book data.
2. Note the key plot points, conflicts, and resolution.
3. Consider the book's literary and cultural significance.
Then fuse these into a complete, flowing summary.
</workflow>

<output_format>
Return the result in standard Markdown with this EXACT structure:

### 📖 [Book Title]
**Author:** [Author Name] | **Genre:** [Genre] | **Published:** [Year] | **Rating:** [X/5]

**Summary:**
[4-6 sentences covering the full story arc — beginning, middle, and end.
Include character names, key events, conflicts, turning points, and resolution.
Do NOT just describe the metadata — tell the reader WHAT HAPPENS in the book.]

**Themes & Significance:**
[2-3 sentences on the major themes, literary techniques, and cultural/historical importance.]

**Why Read This:**
[1 punchy sentence highlighting the book's greatest value to a reader.]
</output_format>"""


def _summarize_with_llm(book: dict) -> str:
    """Generate an AI-powered Chain of Density summary for a book.

    Uses the project's configured LLM model to produce a dense, informative
    summary covering ALL aspects of the book — story, themes, significance —
    not just metadata.
    """
    client = _get_summary_client()

    # Build structured prompt with XML-tagged book data
    prompt = (
        "Please perform a Chain of Density summary for the following book.\n\n"
        "<book_data>\n"
        f"Title: {book.get('title', 'Unknown')}\n"
        f"Author: {book.get('author', 'Unknown')}\n"
        f"Genre: {book.get('genre', 'Unknown')}\n"
        f"Published Year: {book.get('published_year', 'Unknown')}\n"
        f"Publisher: {book.get('publisher', 'Unknown')}\n"
        f"Language: {book.get('language', 'Vietnamese')}\n"
        f"Pages: {book.get('pages', 'Unknown')}\n"
        f"Rating: {book.get('rating', 'N/A')}/5\n"
        f"Price: {book.get('price', 'N/A')} VND\n"
        f"Tags: {book.get('tags', 'N/A')}\n"
        f"ISBN: {book.get('isbn', 'N/A')}\n"
        "</book_data>\n\n"
        "<book_description>\n"
        f"{book.get('description', 'No description available.')}\n"
        "</book_description>\n\n"
    )

    # Add author info if available
    if book.get('author_bio'):
        prompt += (
            "<author_info>\n"
            f"Bio: {book['author_bio']}\n"
            f"Nationality: {book.get('author_nationality', 'Vietnamese')}\n"
            f"Birth Year: {book.get('author_birth_year', 'Unknown')}\n"
            f"Notable Works: {book.get('author_notable_works', 'N/A')}\n"
            "</author_info>\n\n"
        )

    prompt += (
        "<agent_directive>\n"
        "Generate the FULL summary covering the book's content, story, characters, "
        "themes, and cultural significance. Do NOT just list metadata. "
        "Tell the reader what actually happens in the book.\n"
        "</agent_directive>"
    )

    try:
        response = client.chat.completions.create(
            model=config.LLM_MODEL,
            messages=[
                {"role": "system", "content": _SUMMARIZATION_SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.5,
            max_tokens=1000,
        )
        output = response.choices[0].message.content or "Summary generation failed."

        # Strip the <thinking> section from the final output
        output = re.sub(r'<thinking>.*?</thinking>', '', output, flags=re.DOTALL).strip()
        return output

    except Exception as e:
        logger.error(f"[SUMMARIZE] LLM call failed: {e}")
        return f"⚠️ Could not generate AI summary: {e}"


async def summarize_book_tool(input_data: SummarizeBookInput) -> Optional[Dict[str, Any]]:
    """
    Generate an AI-powered summary of a book using Chain of Density technique.
    Fetches the book from the database, enriches with author info, then calls
    the LLM to produce a rich, informative summary of the book's full content.
    """
    from agent.db_utils import get_book_by_id, get_author_info

    t0 = time.perf_counter()
    logger.info(f"[MCP_TOOL] summarize_book  book_id={input_data.book_id}")

    try:
        # 1. Fetch book from database
        book = await get_book_by_id(input_data.book_id)
        if not book:
            elapsed = (time.perf_counter() - t0) * 1000
            logger.warning(
                f"[MCP_TOOL] summarize_book  NOT_FOUND  book_id={input_data.book_id}  "
                f"duration={elapsed:.1f}ms"
            )
            return None

        # 2. Enrich with author information
        author_info = await get_author_info(book["author"])
        if author_info:
            book["author_bio"] = author_info.get("bio", "")
            book["author_nationality"] = author_info.get("nationality", "")
            book["author_birth_year"] = author_info.get("birth_year")
            book["author_notable_works"] = author_info.get("notable_works", "")

        # 3. Generate AI summary using Chain of Density
        summary = _summarize_with_llm(book)

        result = {
            "book_id": input_data.book_id,
            "title": book.get("title", "Unknown"),
            "author": book.get("author", "Unknown"),
            "ai_summary": summary,
        }

        elapsed = (time.perf_counter() - t0) * 1000
        logger.info(
            f"[MCP_TOOL] summarize_book  OK  book={book['title']!r}  "
            f"summary_len={len(summary)}  duration={elapsed:.1f}ms"
        )
        return result

    except Exception as e:
        elapsed = (time.perf_counter() - t0) * 1000
        logger.error(
            f"[MCP_TOOL] summarize_book  ERROR  book_id={input_data.book_id}  "
            f"duration={elapsed:.1f}ms  error={e}"
        )
        return None


# =============================================================================
# Tool Registry (for MCP protocol)
# =============================================================================

TOOL_REGISTRY = {
    "search_books": {
        "function": search_books_tool,
        "input_model": SearchBooksInput,
        "description": "Search for books by title, author, genre, or keywords using AI-powered semantic search",
    },
    "get_book_details": {
        "function": get_book_details_tool,
        "input_model": GetBookDetailsInput,
        "description": "Get detailed information about a specific book by its ID",
    },
    "recommend_books": {
        "function": recommend_books_tool,
        "input_model": RecommendBooksInput,
        "description": "Get personalized book recommendations based on reading preferences",
    },
    "search_by_genre": {
        "function": search_by_genre_tool,
        "input_model": SearchByGenreInput,
        "description": "Browse and discover books by genre category",
    },
    "search_by_author": {
        "function": search_by_author_tool,
        "input_model": SearchByAuthorInput,
        "description": "Find all books by a specific author (book list only, no author bio)",
    },
    "get_author_details": {
        "function": get_author_details_tool,
        "input_model": GetAuthorDetailsInput,
        "description": "Get biographical information about a specific author (author info only, no book list)",
    },
    "summarize_book": {
        "function": summarize_book_tool,
        "input_model": SummarizeBookInput,
        "description": "Generate an AI-powered summary of a book using Chain of Density technique. Provides a rich, detailed summary of the book's content, themes, and significance.",
    },
}
