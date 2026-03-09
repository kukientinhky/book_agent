"""
Database utilities for SQLite book database.
Handles all CRUD operations for books, authors, and conversation sessions.
"""
import sqlite3
import aiosqlite
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path

import config

logger = logging.getLogger(__name__)

DB_PATH = config.DATABASE_PATH


def get_sync_connection() -> sqlite3.Connection:
    """Get a synchronous database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


async def get_connection() -> aiosqlite.Connection:
    """Get an async database connection."""
    conn = await aiosqlite.connect(DB_PATH)
    conn.row_factory = aiosqlite.Row
    await conn.execute("PRAGMA journal_mode=WAL")
    await conn.execute("PRAGMA foreign_keys=ON")
    return conn


async def init_database():
    """Initialize the database schema."""
    conn = await get_connection()
    try:
        await conn.executescript("""
            CREATE TABLE IF NOT EXISTS authors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                bio TEXT DEFAULT '',
                nationality TEXT DEFAULT 'Vietnamese',
                birth_year INTEGER,
                notable_works TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                genre TEXT NOT NULL,
                published_year INTEGER,
                publisher TEXT,
                description TEXT DEFAULT '',
                language TEXT DEFAULT 'Vietnamese',
                pages INTEGER,
                isbn TEXT,
                rating REAL CHECK(rating >= 0 AND rating <= 5),
                price REAL CHECK(price >= 0),
                tags TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                user_id TEXT,
                metadata TEXT DEFAULT '{}',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
                role TEXT NOT NULL CHECK(role IN ('user', 'assistant', 'system')),
                content TEXT NOT NULL,
                metadata TEXT DEFAULT '{}',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE INDEX IF NOT EXISTS idx_books_author ON books(author);
            CREATE INDEX IF NOT EXISTS idx_books_genre ON books(genre);
            CREATE INDEX IF NOT EXISTS idx_books_title ON books(title);
            CREATE INDEX IF NOT EXISTS idx_messages_session ON messages(session_id);
            CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);
        """)
        await conn.commit()
        logger.info("Database initialized successfully")
    finally:
        await conn.close()


def init_database_sync():
    """Synchronous database initialization."""
    conn = get_sync_connection()
    try:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS authors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                bio TEXT DEFAULT '',
                nationality TEXT DEFAULT 'Vietnamese',
                birth_year INTEGER,
                notable_works TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                genre TEXT NOT NULL,
                published_year INTEGER,
                publisher TEXT,
                description TEXT DEFAULT '',
                language TEXT DEFAULT 'Vietnamese',
                pages INTEGER,
                isbn TEXT,
                rating REAL CHECK(rating >= 0 AND rating <= 5),
                price REAL CHECK(price >= 0),
                tags TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                user_id TEXT,
                metadata TEXT DEFAULT '{}',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
                role TEXT NOT NULL CHECK(role IN ('user', 'assistant', 'system')),
                content TEXT NOT NULL,
                metadata TEXT DEFAULT '{}',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE INDEX IF NOT EXISTS idx_books_author ON books(author);
            CREATE INDEX IF NOT EXISTS idx_books_genre ON books(genre);
            CREATE INDEX IF NOT EXISTS idx_books_title ON books(title);
            CREATE INDEX IF NOT EXISTS idx_messages_session ON messages(session_id);
            CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);
        """)
        conn.commit()
        logger.info("Database initialized successfully (sync)")
    finally:
        conn.close()


# =============================================================================
# Book CRUD Operations
# =============================================================================

async def insert_book(book_data: Dict[str, Any]) -> int:
    """Insert a book into the database. Returns the book ID."""
    conn = await get_connection()
    try:
        cursor = await conn.execute("""
            INSERT INTO books (title, author, genre, published_year, publisher,
                             description, language, pages, isbn, rating, price, tags)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            book_data["title"], book_data["author"], book_data["genre"],
            book_data.get("published_year"), book_data.get("publisher"),
            book_data.get("description", ""), book_data.get("language", "Vietnamese"),
            book_data.get("pages"), book_data.get("isbn"),
            book_data.get("rating"), book_data.get("price"),
            book_data.get("tags", "")
        ))
        await conn.commit()
        return cursor.lastrowid
    finally:
        await conn.close()


def insert_book_sync(book_data: Dict[str, Any]) -> int:
    """Synchronous version of insert_book."""
    conn = get_sync_connection()
    try:
        cursor = conn.execute("""
            INSERT INTO books (title, author, genre, published_year, publisher,
                             description, language, pages, isbn, rating, price, tags)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            book_data["title"], book_data["author"], book_data["genre"],
            book_data.get("published_year"), book_data.get("publisher"),
            book_data.get("description", ""), book_data.get("language", "Vietnamese"),
            book_data.get("pages"), book_data.get("isbn"),
            book_data.get("rating"), book_data.get("price"),
            book_data.get("tags", "")
        ))
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


async def get_book_by_id(book_id: int) -> Optional[Dict[str, Any]]:
    """Get a book by its ID."""
    conn = await get_connection()
    try:
        sql = "SELECT * FROM books WHERE id = ?"
        params = (book_id,)
        logger.info(f"[DB_QUERY] get_book_by_id  SQL={sql}  params={params}")
        cursor = await conn.execute(sql, params)
        row = await cursor.fetchone()
        logger.info(f"[DB_QUERY] get_book_by_id  found={row is not None}")
        if row:
            return dict(row)
        return None
    finally:
        await conn.close()


async def search_books_db(
    query: str = "",
    genre: Optional[str] = None,
    author: Optional[str] = None,
    limit: int = 10
) -> List[Dict[str, Any]]:
    """Search books in the database using keyword matching."""
    conn = await get_connection()
    try:
        conditions = []
        params = []

        if query:
            conditions.append(
                "(title LIKE ? OR author LIKE ? OR description LIKE ? OR tags LIKE ?)"
            )
            q = f"%{query}%"
            params.extend([q, q, q, q])

        if genre:
            conditions.append("genre LIKE ?")
            params.append(f"%{genre}%")

        if author:
            conditions.append("author LIKE ?")
            params.append(f"%{author}%")

        where_clause = " AND ".join(conditions) if conditions else "1=1"
        sql = f"SELECT * FROM books WHERE {where_clause} ORDER BY rating DESC NULLS LAST LIMIT ?"
        params.append(limit)

        logger.info(f"[DB_QUERY] search_books_db  SQL={sql}  params={params}")
        cursor = await conn.execute(sql, params)
        rows = await cursor.fetchall()
        results = [dict(row) for row in rows]
        logger.info(f"[DB_QUERY] search_books_db  rows_returned={len(results)}")
        return results
    finally:
        await conn.close()


async def get_all_books(limit: int = 50) -> List[Dict[str, Any]]:
    """Get all books from the database."""
    conn = await get_connection()
    try:
        cursor = await conn.execute(
            "SELECT * FROM books ORDER BY rating DESC NULLS LAST LIMIT ?", (limit,)
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        await conn.close()


async def get_books_by_genre(genre: str, limit: int = 10) -> List[Dict[str, Any]]:
    """Get books by genre."""
    conn = await get_connection()
    try:
        sql = "SELECT * FROM books WHERE genre LIKE ? ORDER BY rating DESC NULLS LAST LIMIT ?"
        params = (f"%{genre}%", limit)
        logger.info(f"[DB_QUERY] get_books_by_genre  SQL={sql}  params={params}")
        cursor = await conn.execute(sql, params)
        rows = await cursor.fetchall()
        results = [dict(row) for row in rows]
        logger.info(f"[DB_QUERY] get_books_by_genre  rows_returned={len(results)}")
        return results
    finally:
        await conn.close()


async def get_books_by_author(author: str, limit: int = 10) -> List[Dict[str, Any]]:
    """Get books by author."""
    conn = await get_connection()
    try:
        sql = "SELECT * FROM books WHERE author LIKE ? ORDER BY published_year DESC NULLS LAST LIMIT ?"
        params = (f"%{author}%", limit)
        logger.info(f"[DB_QUERY] get_books_by_author  SQL={sql}  params={params}")
        cursor = await conn.execute(sql, params)
        rows = await cursor.fetchall()
        results = [dict(row) for row in rows]
        logger.info(f"[DB_QUERY] get_books_by_author  rows_returned={len(results)}")
        return results
    finally:
        await conn.close()


async def get_all_genres() -> List[str]:
    """Get all unique genres."""
    conn = await get_connection()
    try:
        cursor = await conn.execute("SELECT DISTINCT genre FROM books ORDER BY genre")
        rows = await cursor.fetchall()
        return [row[0] for row in rows]
    finally:
        await conn.close()


async def get_all_authors() -> List[str]:
    """Get all unique authors."""
    conn = await get_connection()
    try:
        cursor = await conn.execute("SELECT DISTINCT author FROM books ORDER BY author")
        rows = await cursor.fetchall()
        return [row[0] for row in rows]
    finally:
        await conn.close()


async def get_book_count() -> int:
    """Get total number of books."""
    conn = await get_connection()
    try:
        cursor = await conn.execute("SELECT COUNT(*) FROM books")
        row = await cursor.fetchone()
        return row[0]
    finally:
        await conn.close()


# =============================================================================
# Author CRUD Operations
# =============================================================================

async def insert_author(author_data: Dict[str, Any]) -> int:
    """Insert an author into the database."""
    conn = await get_connection()
    try:
        cursor = await conn.execute("""
            INSERT OR IGNORE INTO authors (name, bio, nationality, birth_year, notable_works)
            VALUES (?, ?, ?, ?, ?)
        """, (
            author_data["name"], author_data.get("bio", ""),
            author_data.get("nationality", "Vietnamese"),
            author_data.get("birth_year"), author_data.get("notable_works", "")
        ))
        await conn.commit()
        return cursor.lastrowid
    finally:
        await conn.close()


def insert_author_sync(author_data: Dict[str, Any]) -> int:
    """Synchronous version of insert_author."""
    conn = get_sync_connection()
    try:
        cursor = conn.execute("""
            INSERT OR IGNORE INTO authors (name, bio, nationality, birth_year, notable_works)
            VALUES (?, ?, ?, ?, ?)
        """, (
            author_data["name"], author_data.get("bio", ""),
            author_data.get("nationality", "Vietnamese"),
            author_data.get("birth_year"), author_data.get("notable_works", "")
        ))
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


async def get_author_info(author_name: str) -> Optional[Dict[str, Any]]:
    """Get author information by name."""
    conn = await get_connection()
    try:
        sql = "SELECT * FROM authors WHERE name LIKE ?"
        params = (f"%{author_name}%",)
        logger.info(f"[DB_QUERY] get_author_info  SQL={sql}  params={params}")
        cursor = await conn.execute(sql, params)
        row = await cursor.fetchone()
        logger.info(f"[DB_QUERY] get_author_info  found={row is not None}")
        if row:
            return dict(row)
        return None
    finally:
        await conn.close()


# =============================================================================
# Session & Message Operations
# =============================================================================

async def create_session(session_id: str, user_id: Optional[str] = None) -> str:
    """Create a new chat session."""
    conn = await get_connection()
    try:
        await conn.execute(
            "INSERT OR IGNORE INTO sessions (id, user_id) VALUES (?, ?)",
            (session_id, user_id)
        )
        await conn.commit()
        return session_id
    finally:
        await conn.close()


async def save_message(session_id: str, role: str, content: str, metadata: str = "{}"):
    """Save a message to the conversation history."""
    conn = await get_connection()
    try:
        # Ensure session exists
        await conn.execute(
            "INSERT OR IGNORE INTO sessions (id) VALUES (?)", (session_id,)
        )
        await conn.execute("""
            INSERT INTO messages (session_id, role, content, metadata)
            VALUES (?, ?, ?, ?)
        """, (session_id, role, content, metadata))
        await conn.commit()
    finally:
        await conn.close()


async def get_conversation_history(
    session_id: str, limit: int = 20
) -> List[Dict[str, Any]]:
    """Get conversation history for a session."""
    conn = await get_connection()
    try:
        cursor = await conn.execute("""
            SELECT id, role, content, created_at
            FROM (
                SELECT id, role, content, created_at
                FROM messages
                WHERE session_id = ?
                ORDER BY created_at DESC, id DESC
                LIMIT ?
            ) recent_messages
            ORDER BY created_at ASC, id ASC
        """, (session_id, limit))
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        await conn.close()


async def clear_session(session_id: str):
    """Clear all messages in a session."""
    conn = await get_connection()
    try:
        await conn.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
        await conn.commit()
    finally:
        await conn.close()


async def get_all_sessions(limit: int = 50) -> List[Dict[str, Any]]:
    """Get all chat sessions with their message counts, previews, and last activity."""
    conn = await get_connection()
    try:
        cursor = await conn.execute("""
            SELECT 
                s.id,
                s.created_at,
                s.updated_at,
                COUNT(m.id) as message_count,
                MAX(m.created_at) as last_message_at,
                (SELECT content FROM messages 
                 WHERE session_id = s.id AND role = 'user' 
                 ORDER BY created_at ASC LIMIT 1) as preview
            FROM sessions s
            LEFT JOIN messages m ON s.id = m.session_id
            GROUP BY s.id
            HAVING message_count > 0
            ORDER BY last_message_at DESC
            LIMIT ?
        """, (limit,))
        rows = await cursor.fetchall()
        
        results = []
        for row in rows:
            d = dict(row)
            # Append Z to UTC timestamps so JS parses correctly
            if d.get("created_at") and not d["created_at"].endswith("Z"):
                d["created_at"] += "Z"
            if d.get("updated_at") and not d["updated_at"].endswith("Z"):
                d["updated_at"] += "Z"
            if d.get("last_message_at") and not d["last_message_at"].endswith("Z"):
                d["last_message_at"] += "Z"
            
            # Truncate preview to prevent long strings in UI
            if d.get("preview"):
                if len(d["preview"]) > 50:
                    d["preview"] = d["preview"][:50] + "..."
            
            results.append(d)
        return results
    finally:
        await conn.close()
