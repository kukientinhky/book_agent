# 📚 BookWise AI — Project Summary

> **AI Book Education Information Agent** — A fully functional AI agent for Vietnamese books using RAG, MCP Tools, Guardrails, and Observability.

---

## 1. Project Overview

**BookWise AI** is an end-to-end AI-powered chatbot agent that helps users discover, explore, and learn about **Vietnamese literature and books**. The agent uses:

- **RAG (Retrieval-Augmented Generation)** — combines vector similarity search (ChromaDB) with keyword search (SQLite) to retrieve relevant book data before generating responses.
- **Pydantic AI Framework** — uses `pydantic_ai.Agent` with `@tool_plain` decorators to automatically dispatch tools like `search_books`, `get_book_details`, `recommend_books`, `search_by_genre`, `search_by_author`, `get_author_details`, and `summarize_book` — **7 tools with strict single-responsibility design**.
- **MCP (Model Context Protocol)** — a standardized server exposing the same tools via the MCP protocol over stdio.
- **Guardrails** — multi-layer safety: topic restriction, toxicity filtering, prompt injection detection, and input validation.
- **Observability** — full request/response metrics collection, JSONL logging, and a real-time dashboard.
- **Streamlit UI** — a professional 4-page web interface with Chat, Library, Dashboard, and Admin panels.

### Tech Stack

| Layer | Technology |
|---|---|
| LLM Provider | **OpenRouter** (OpenAI-compatible API) → `openai/gpt-4o-mini` |
| AI Agent Framework | **Pydantic AI** (`pydantic_ai.Agent` with `@tool_plain` decorators) |
| Embeddings | **OpenRouter** → `openai/text-embedding-3-small` |
| Vector Store | **ChromaDB** (persistent, cosine similarity) |
| Database | **SQLite** (via `aiosqlite` for async) |
| Backend API | **FastAPI** + **Uvicorn** |
| Frontend UI | **Streamlit** |
| Data Models | **Pydantic v2** |
| Guardrails | **better-profanity** + custom regex patterns |
| MCP Protocol | `mcp` Python SDK |
| Observability | Custom `MetricsCollector` + `structlog` |
| Doc Processing | **PyPDF2**, **python-docx**, **pandas**, **openpyxl** |
| Language | **Python ≥ 3.10** |

---

## 2. Folder Structure

```
workshop2nocopilotkit/
├── config.py                  # Central configuration (env vars, paths, settings)
├── run.py                     # Entry point — starts FastAPI/Uvicorn server
├── pyproject.toml             # Project metadata & dependencies
├── requirements.txt           # Pip dependencies
├── .env.example               # Environment variable template
├── .gitignore                 # Git ignore rules
├── README.md                  # Project readme
│
├── agent/                     # 🧠 Core AI Agent Module
│   ├── __init__.py
│   ├── agent.py               # Main chat function — Pydantic AI Agent + 7 tool decorators
│   ├── api.py                 # FastAPI REST API endpoints
│   ├── models.py              # Pydantic data models (Book, Author, Chat, Search, etc.)
│   ├── prompts.py             # System prompts & guardrail rejection messages
│   ├── db_utils.py            # SQLite CRUD operations (books, authors, sessions)
│   └── vector_store.py        # ChromaDB vector store (embeddings, indexing, search)
│
├── guardrails/                # 🛡️ Safety & Input Validation
│   ├── __init__.py
│   └── guardrails.py          # Topic restriction, toxicity filter, prompt injection detection
│
├── ingestion/                 # 📥 Data Ingestion Pipeline
│   ├── __init__.py
│   ├── extract_files.py       # File extractors (CSV, PDF, DOCX, TXT)
│   ├── chunker.py             # Text chunking with overlap for RAG
│   └── ingest.py              # Main ingestion pipeline (file → DB + vector store)
│
├── mcp_tools/                 # 🔌 MCP (Model Context Protocol) Server
│   ├── __init__.py
│   ├── server.py              # MCP server setup (stdio transport)
│   └── tools.py               # 7 MCP tool definitions with Pydantic validation (single-responsibility design)
│
├── observability/             # 📊 Monitoring & Metrics
│   ├── __init__.py
│   └── metrics.py             # MetricsCollector, RequestTimer, JSONL logging, setup_logging
│
├── scripts/                   # 🔧 Utility Scripts
│   ├── __init__.py
│   ├── init_data.py           # Initialize DB & vector store with sample data
│   └── generate_test_pdf.py   # Generate test PDF for RAG upload testing
│
├── data/                      # 📁 Data & Sample Datasets
│   ├── __init__.py
│   ├── sample_data.py         # 8 curated Vietnamese books + 7 authors with rich metadata
│   ├── sample_books.csv       # Sample CSV for upload testing
│   ├── test_upload_books.csv  # Test CSV with more books
│   ├── test_upload_content.txt # Test text file
│   ├── test_vietnamese_literature.pdf  # Generated test PDF
│   ├── test_queries.md        # Sample queries for testing
│   └── test_api.py            # API test script
│
├── tests/                     # 🧪 Unit Tests
│   ├── __init__.py
│   ├── test_guardrails.py     # Guardrail tests
│   ├── test_ingestion.py      # Ingestion pipeline tests
│   ├── test_models.py         # Pydantic model tests
│   └── test_observability.py  # Observability tests
│
└── ui/                        # 🎨 Streamlit Frontend
    ├── app.py                 # Full Streamlit app (Chat, Library, Dashboard, Admin)
    └── assets/                # SVG avatars for chat UI
        ├── bot_avatar.svg
        └── user_avatar.svg
```

---

## 3. Module-by-Module Deep Dive

### 3.1 `config.py` — Central Configuration

Loads all settings from `.env` via `python-dotenv`. Key configurations:

| Config | Purpose | Default |
|---|---|---|
| `OPENROUTER_API_KEY` | API key for OpenRouter LLM & embeddings | (from `.env`) |
| `OPENROUTER_BASE_URL` | OpenAI-compatible API endpoint | `https://openrouter.ai/api/v1` |
| `LLM_MODEL` | Chat completion model | `openai/gpt-4o-mini` |
| `EMBEDDING_MODEL` | Embedding model | `openai/text-embedding-3-small` |
| `APP_PORT` | FastAPI server port | `8058` |
| `STREAMLIT_PORT` | Streamlit UI port | `8501` |
| `DATABASE_PATH` | SQLite database path | `data/books.db` |
| `CHROMA_PERSIST_DIR` | ChromaDB storage directory | `data/chroma_db` |
| `MAX_INPUT_LENGTH` | Max user message length | `2000` |
| `ENABLE_TOXICITY_FILTER` | Toggle profanity filter | `true` |
| `ENABLE_TOPIC_RESTRICTION` | Toggle topic guardrail | `true` |
| `ADMIN_PASSWORD` | Admin upload password | `admin123` |

Conditionally patches `sqlite3` with `pysqlite3` for ChromaDB compatibility — only applied when the system SQLite version is below 3.35.0 (skipped on Python 3.13 / SQLite 3.50+).

---

### 3.2 `agent/agent.py` — Core AI Agent (Pydantic AI + MCP Integration)

The heart of the system. Uses the **Pydantic AI** `Agent` class connected to the MCP server via `MCPServerStdio`.

#### Chat Flow (5 Steps):
```
User Message
    │
    ▼
1. sanitize_input()          ← Remove control chars, limit length
    │
    ▼
2. check_guardrails()        ← Topic, toxicity, injection, length checks
    │ (if rejected → return rejection message)
    ▼
3. Build Context             ← Load conversation history (last 10 messages)
    │                          Convert to Pydantic AI ModelMessage format
    ▼
4. book_agent.run()          ← Pydantic AI dispatches tools via MCP protocol
    │                          model: gpt-4o-mini via OpenRouter
    │                          7 tools from mcp_tools/server.py (stdio)
    ▼
5. Return ChatResponse       ← Final message + sources + tools_used + metadata
```

#### 7 Tools Provided by MCP Server (`mcp_tools/server.py`) — Single Responsibility Design:

| Tool | Description | Key Args | Returns |
|---|---|---|---|
| `search_books` | Hybrid search (vector + keyword) | `query`, `genre_filter`, `author_filter`, `limit` | Book list — `author` field is **name string only** |
| `get_book_details` | Get full book info by ID | `book_id` | Book fields — `author` is **name only**, no bio |
| `recommend_books` | Vector-based recommendations | `preferences`, `genre`, `limit` | Book list |
| `search_by_genre` | Browse books by genre | `genre`, `limit` | Book list |
| `search_by_author` | Find all books by an author (books only) | `author`, `limit` | **Book list only** — no author bio |
| `get_author_details` | Get author biography + known works | `author_name` | `{name, bio, nationality, birth_year, notable_works, famous_books: [titles]}` |
| `summarize_book` | AI-powered Chain of Density summary | `book_id` | Rich Markdown summary |

> **Single Responsibility Rule**: Book tools return author as a **name string only**. Author bio and known books are returned **exclusively** by `get_author_details`, with `famous_books` as a list of title strings (no book detail objects).

> **Author-bio chunk filtering**: `search_books` and related tools filter out `chunk_type=="author_bio"` chunks from vector results so author biographies never appear in book search results.

#### Key Design Patterns:
- **Pydantic AI + MCP Integration** — agent connects to MCP server via `MCPServerStdio`
- **Automatic tool dispatch** — tools discovered from MCP server, dispatched via stdio protocol
- **Hybrid search merging** — deduplicates results from vector search and database search
- **Guardrails-first** — rejects invalid input before any `agent.run()` call
- **RequestTimer context manager** — automatically records metrics for every request
- **Single-responsibility tools** — each tool does exactly ONE thing; book tools return author names, not bios

---

### 3.3 `agent/api.py` — FastAPI REST API (275 lines)

Exposes the agent functionality via HTTP endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/chat` | Main chat endpoint (runs full agent pipeline) |
| `GET` | `/chat/sessions/{id}` | Get conversation history |
| `DELETE` | `/chat/sessions/{id}` | Clear session history |
| `POST` | `/search/vector` | Direct vector similarity search |
| `POST` | `/search/hybrid` | Hybrid search (vector + keyword) |
| `GET` | `/books` | List all books |
| `GET` | `/genres` | List all genres |
| `GET` | `/authors` | List all authors |
| `POST` | `/admin/upload` | Upload & ingest document (admin) |
| `GET` | `/health` | Health check (DB, vector store, LLM) |
| `GET` | `/metrics` | Performance metrics |
| `GET` | `/stats` | DB & vector store statistics |

Features:
- **CORS middleware** — allows all origins for development
- **Startup event** — initializes database and logging
- **File upload** — supports CSV, PDF, DOCX, DOC, TXT, MD
- **Global exception handler** — returns structured `ErrorResponse`
- **Swagger docs** — auto-generated at `/docs`

---

### 3.4 `agent/models.py` — Pydantic Data Models (200 lines)

All data structures used across the application:

- **`Book`** — 14 fields (title, author, genre, description, rating, price, tags, etc.)
- **`Author`** — 6 fields (name, bio, nationality, birth_year, notable_works)
- **`SearchType`** enum — `VECTOR`, `KEYWORD`, `HYBRID`
- **`Genre`** enum — 11 genres (fiction, poetry, children, etc.)
- **`ChatRequest`** — message, session_id, user_id, search_type
- **`ChatResponse`** — message, session_id, sources, tools_used, guardrail info
- **`SearchRequest` / `SearchResponse`** — query with filters and results
- **`ChunkResult`** — vector search result with score validation (0.0–1.0)
- **`IngestionConfig` / `IngestionResult`** — document processing params and stats
- **`HealthStatus`** — system health (DB, vector store, LLM connection)
- **`ErrorResponse`** — structured error with type and details

---

### 3.5 `agent/prompts.py` — System Prompts (88 lines)

**`SYSTEM_PROMPT`** — Defines the agent personality as **"BookWise AI"**:
- Specialized in Vietnamese books and literature
- 4 capabilities: Book Search, Book Information, Recommendations, FAQ
- 5 available tools listed explicitly
- Strict boundaries: ONLY book-related topics, no prompt leakage
- Friendly librarian conversation style

**`GUARDRAIL_REJECTION_MESSAGES`** — Pre-written rejection messages for:
- `off_topic` — politely redirects to books
- `toxic` — promotes reading instead
- `prompt_injection` — reasserts identity
- `too_long` — asks to shorten

**`TOPIC_CLASSIFICATION_PROMPT`** — Template for LLM-based topic classification (used for edge cases).

---

### 3.6 `agent/db_utils.py` — Database Operations (465 lines)

SQLite database layer with both **async** (`aiosqlite`) and **sync** versions:

#### Schema (4 tables):
```sql
authors    (id, name, bio, nationality, birth_year, notable_works, timestamps)
books      (id, title, author, genre, published_year, publisher, description,
            language, pages, isbn, rating, price, tags, timestamps)
sessions   (id, user_id, metadata, timestamps)
messages   (id, session_id, role, content, metadata, created_at)
```

#### Key Operations:
- `init_database()` / `init_database_sync()` — create tables + indexes
- `insert_book()` / `insert_book_sync()` — add book to DB
- `search_books_db()` — keyword search with LIKE queries across title/author/description/tags
- `get_books_by_genre()` / `get_books_by_author()` — filtered queries
- `create_session()` / `save_message()` / `get_conversation_history()` — session management
- WAL journal mode enabled for better concurrent performance
- Foreign keys enabled for referential integrity

---

### 3.7 `agent/vector_store.py` — ChromaDB Vector Store (401 lines)

Manages semantic search using **ChromaDB** with **OpenRouter embeddings**:

#### Custom Embedding Function:
```python
class OpenRouterEmbeddingFunction(EmbeddingFunction):
    # Uses OpenRouter API (text-embedding-3-small) to generate embeddings
    # Implements ChromaDB's EmbeddingFunction interface
```

#### Indexing Strategy (per book → 3 chunks):
1. **Book Info chunk** — Title + Author + Genre + Publisher + Year + Language
2. **Description chunk** — Book title + author + full description
3. **Tags/Categorization chunk** — Genre + Tags + Rating

#### Search Functions:
- **`vector_search()`** — pure cosine similarity search with optional genre/author filters
- **`hybrid_search()`** — combines vector similarity with a second embedding query, merges and deduplicates results, sorts by score
- **`generate_embedding()`** — single text → embedding vector
- **`generate_embeddings_batch()`** — batch embedding generation
- Distance-to-similarity conversion: `score = max(0, 1 - distance)`
- Batch processing in groups of 100 for ChromaDB limits

---

### 3.8 `guardrails/guardrails.py` — Safety System (241 lines)

Multi-layer input validation pipeline:

#### Layer 1: Input Length
- Max `2000` chars (configurable), rejects empty messages

#### Layer 2: Prompt Injection Detection
- 18 regex patterns detecting common attacks:
  - `"ignore previous instructions"`, `"you are now a"`, `"reveal your prompt"`
  - `"jailbreak"`, `"DAN mode"`, `"[SYSTEM]"`, `"<|im_start|>"`, etc.

#### Layer 3: Toxicity Filter
- Uses `better-profanity` library for profanity detection
- Configurable on/off via `ENABLE_TOXICITY_FILTER`

#### Layer 4: Topic Restriction
- **Keyword-based local classifier** (no LLM call needed)
- `BOOK_RELATED_KEYWORDS` — 40+ English + Vietnamese book terms
- `OFF_TOPIC_INDICATORS` — weather, stocks, cooking, sports, politics, coding, math
- Greetings always allowed
- Short messages (≤5 words) allowed as conversational
- Default: **allow** (agent's system prompt handles edge cases)

#### Tool Input Validation:
- `search_books` — query must be 2-500 chars
- `get_book_details` — book_id must be valid integer
- `recommend_books` — preferences must be ≥3 chars
- `get_author_details` — author_name must be ≥2 chars

---

### 3.9 `ingestion/` — Data Ingestion Pipeline

#### `extract_files.py` (190 lines) — File Extractors:
| Format | Function | Returns |
|---|---|---|
| CSV | `extract_csv()` | List of book dicts (structured) |
| PDF | `extract_pdf()` | Raw text via PyPDF2 |
| DOCX | `extract_docx()` | Text from paragraphs + tables |
| TXT/MD | `extract_text()` | Raw text content |

- `extract_file()` — router function that picks the right extractor by file extension
- CSV parser maps flexible column names (e.g., `title`, `Title`, `genre`, `Genre`, `category`)

#### `chunker.py` (114 lines) — Text Chunking:
- Splits by paragraphs first, then by sentences if chunks are too large
- **Configurable**: `chunk_size=500`, `chunk_overlap=50`
- Overlap ensures context is preserved across chunk boundaries
- Handles edge case of single paragraphs exceeding 1.5x chunk_size

#### `ingest.py` (151 lines) — Main Pipeline:
```
File → extract_file() → {books list OR raw text}
                              │                │
                    CSV path ─┘                └─ Text path (PDF/DOCX/TXT)
                    │                              │
            insert_book_sync()               chunk_text()
            add_book_to_vector_store()       add_document_chunks()
            insert_author_sync()
```
- `ingest_file()` — processes a single uploaded file
- `ingest_books_data()` — batch-loads a list of book dictionaries (used for sample data)

---

### 3.10 `mcp_tools/` — Model Context Protocol Server

#### `tools.py`:
7 tools with **Pydantic input validation** and **strict single-responsibility design**:

| Tool | Input Model | What it does | Returns |
|---|---|---|---|
| `search_books_tool` | `SearchBooksInput` | Hybrid/vector/keyword search; filters author-bio chunks | Book list — `author` name only |
| `get_book_details_tool` | `GetBookDetailsInput` | Fetch book by ID | Book fields — `author` name only |
| `recommend_books_tool` | `RecommendBooksInput` | Vector similarity + genre supplementation | Book list |
| `search_by_genre_tool` | `SearchByGenreInput` | DB query by genre | Book list |
| `search_by_author_tool` | `SearchByAuthorInput` | DB query by author name — **books only** | Book list — no bio |
| `get_author_details_tool` | `GetAuthorDetailsInput` | Author bio + books from DB | `{name, bio, nationality, birth_year, notable_works, famous_books: ["Title", ...]}` |
| `summarize_book_tool` | `SummarizeBookInput` | AI Chain of Density summary | Rich Markdown text |

Each tool has **structured logging** with timing (`perf_counter`) and result counts.

`TOOL_REGISTRY` — maps tool names to their function + input model + description.

#### `server.py` (80 lines):
- Creates MCP `Server("book-education-agent")`
- `@server.list_tools()` — dynamically generates tool schemas from `TOOL_REGISTRY`
- `@server.call_tool()` — validates input via Pydantic, executes tool, returns JSON
- `run_mcp_server()` — runs via `stdio_server()` transport

---

### 3.11 `observability/metrics.py` — Monitoring (309 lines)

#### `RequestMetrics` dataclass:
Tracks per-request: `request_id`, `session_id`, `message_length`, `response_length`, `latency_ms`, `tools_used`, `guardrail_triggered`, `search_type`, `results_count`, `error`.

#### `MetricsCollector` (Singleton):
- **Aggregates**: total requests, error rate, avg/max/min latency, tool usage counts, guardrail trigger rates, unique sessions, search type distribution
- **Persistence**: appends each request to `data/logs/metrics.jsonl`
- **Recovery**: replays JSONL log on startup to restore historical metrics
- **In-memory**: keeps last 100 requests for the dashboard

#### `RequestTimer` (Context Manager):
```python
with RequestTimer(request_id, session_id) as metrics:
    metrics.message_length = len(message)
    # ... do work ...
    metrics.tools_used = ["search_books"]
# Automatically records latency and writes to collector
```

#### `setup_logging()`:
- Configures structured logging format: `timestamp | LEVEL | module | message`
- Reduces noise from `chromadb`, `httpx`, `openai`, `httpcore`

---

### 3.12 `data/sample_data.py` — Sample Dataset (345 lines)

**8 Vietnamese books** with rich metadata:

| # | Title | Author | Genre | Year |
|---|---|---|---|---|
| 1 | Truyện Kiều | Nguyễn Du | Literature | 1820 |
| 2 | Dế Mèn Phiêu Lưu Ký | Tô Hoài | Children | 1941 |
| 3 | Số Đỏ | Vũ Trọng Phụng | Fiction | 1936 |
| 4 | Tắt Đèn | Ngô Tất Tố | Fiction | 1939 |
| 5 | Nỗi Buồn Chiến Tranh | Bảo Ninh | Fiction | 1990 |
| 6 | Cho Tôi Xin Một Vé Đi Tuổi Thơ | Nguyễn Nhật Ánh | Fiction | 2008 |
| 7 | Nhật Ký Trong Tù | Hồ Chí Minh | Poetry | 1960 |
| 8 | Mắt Biếc | Nguyễn Nhật Ánh | Fiction | 2000 |

Each book includes: title, author, genre, published_year, publisher, description (~100 words), language, pages, ISBN, rating, price (VND), tags, author_bio, author_nationality, author_birth_year, author_notable_works.

**7 authors** with bios, nationality, birth years, and notable works.

---

### 3.13 `ui/app.py` — Streamlit Frontend (901 lines)

A polished, dark-themed web UI with **4 pages**:

#### 💬 Chat Page:
- Interactive chat with `st.chat_message`
- Custom SVG avatars for user and bot
- Suggestion cards for first-time users (3 sample queries)
- Shows **Tools Used** (expandable) → **Sources Found** → **Guardrail badges** → **Response**
- Thinking spinner during API calls
- Session management (new session button)

#### 📖 Library Page:
- Stat cards: Total Books, Genres, Authors, Vector Chunks
- Book grid (2-column layout) with:
  - Title, author, year, genre, pages, price, star rating
  - Tags as pill badges
  - Truncated description
- Search bar + Genre filter + Sort (Title / Rating / Year)

#### 📊 Dashboard Page:
- KPI row: Total Requests, Avg Latency, Error Rate, Guardrail Triggers
- Tool Usage bar chart with gradient bars
- Guardrail Activity badges
- Recent Activity feed with color-coded dots (green=ok, yellow=guardrail, red=error)

#### ⚙️ Admin Page:
- File upload (CSV, PDF, DOCX, TXT)
- Admin password authentication
- Ingestion results display
- How-to guide section

#### Design System:
- Dark theme with CSS custom properties (`--primary: #6C63FF`, `--accent: #00D2FF`)
- Inter font (Google Fonts)
- Glassmorphism-style cards with hover effects
- Gradient text for headings
- Custom scrollbar styling

---

### 3.14 `scripts/` — Utilities

#### `init_data.py` (72 lines):
4-step initialization:
1. Initialize database schema
2. Load 8 sample Vietnamese books (via `ingest_books_data`)
3. Index 7 author profiles into vector store
4. Print summary statistics

#### `generate_test_pdf.py` (342 lines):
Generates a 6-page PDF about Vietnamese literature using `fpdf`:
- Overview, Nguyen Du & Truyen Kieu, Early Modern Literature, War Literature, Children's Literature, Poetry, Contemporary Literature, Reading Recommendations, Glossary
- Custom header/footer, formatted sections
- Designed to test the RAG pipeline's PDF extraction and chunking

---

## 4. Architecture Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                     Streamlit UI (port 8501)                 │
│   ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌───────────┐  │
│   │   Chat   │  │ Library  │  │Dashboard │  │   Admin   │  │
│   └────┬─────┘  └────┬─────┘  └────┬─────┘  └─────┬─────┘  │
└────────┼──────────────┼──────────────┼─────────────┼─────────┘
         │    HTTP/JSON  │             │             │
         ▼              ▼             ▼             ▼
┌──────────────────────────────────────────────────────────────┐
│                   FastAPI Server (port 8058)                  │
│   /chat  /search/*  /books  /genres  /authors  /admin/upload │
│   /health    /metrics    /stats                              │
└────────────────────────┬─────────────────────────────────────┘
                         │
              ┌──────────┴──────────┐
              │    Agent Core       │
              │  ┌───────────────┐  │
              │  │  Guardrails   │  │  ← Input validation FIRST
              │  ├───────────────┤  │
              │  │  LLM + Tools  │  │  ← OpenRouter gpt-4o-mini
              │  │  (3 rounds)   │  │    with function calling
              │  ├───────────────┤  │
              │  │  Observability│  │  ← Metrics + logging
              │  └───────────────┘  │
              └──────────┬──────────┘
                         │
           ┌─────────────┼─────────────┐
           ▼             ▼             ▼
    ┌────────────┐ ┌───────────┐ ┌───────────┐
    │  SQLite DB │ │ ChromaDB  │ │ OpenRouter│
    │ books.db   │ │ chroma_db │ │   API     │
    │ (authors,  │ │ (vectors, │ │ (LLM +   │
    │  books,    │ │  chunks)  │ │ embeddings│
    │  sessions) │ │           │ │           │
    └────────────┘ └───────────┘ └───────────┘
```

---

## 5. Key Design Decisions & Techniques

### 5.1 Hybrid RAG Search
The agent doesn't rely on a single search method. `search_books` merges:
1. **Vector search** (ChromaDB cosine similarity) — handles semantic/fuzzy queries
2. **Database keyword search** (SQLite LIKE) — handles exact matches
3. Results are **deduplicated** by chunk_id/book_id, merged, and sorted by score

### 5.2 Multi-Turn Conversation
- Conversation history stored in `messages` table (linked to `sessions`)
- Last 10 messages loaded as context for each LLM call
- Session-based: each browser tab gets a unique session UUID

### 5.3 Guardrails-First Architecture
Input is validated **before** any LLM call, saving API costs:
1. Length check → 2. Prompt injection regex → 3. Profanity filter → 4. Topic classifier
- Tool inputs are also validated before execution

### 5.4 Unified MCP Tool System
Tools are defined in **ONE place** — `mcp_tools/tools.py` — and served via the MCP server:
- **`mcp_tools/server.py`** exposes 7 tools via MCP protocol (stdio transport)
- **`agent/agent.py`** connects to the MCP server via `MCPServerStdio` and uses its tools
- **MCP-compatible clients** (e.g., Claude Desktop, Cursor) can also connect to the same server
- No tool code duplication — MCP server is the single source of truth.

### 5.5 Observability by Default
Every request is automatically timed and logged via `RequestTimer` context manager. Metrics survive server restarts (replayed from JSONL log).

### 5.6 Multi-Chunk Book Indexing
Each book creates 2-3 vector chunks with different focuses (info, description, tags), improving retrieval for diverse query types.

---

## 6. Data Flow Summary

```
                    ┌─────────────────────┐
                    │   User sends message │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │  sanitize_input()   │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │  check_guardrails() │──── REJECTED → return rejection message
                    └──────────┬──────────┘
                               │ PASSED
                    ┌──────────▼──────────┐
                    │  Load History (10)  │
                    │  Build Messages     │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │   LLM Call #1       │
                    │   (with tools)      │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │  Has tool_calls?    │──── NO → Return response
                    └──────────┬──────────┘
                               │ YES
                    ┌──────────▼──────────┐
                    │  validate_tool_input│
                    │  execute_tool()     │
                    │  (vector search +   │
                    │   DB search + merge)│
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │   LLM Call #2       │──── May trigger more tools (max 3 rounds)
                    │   (with results)    │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │  Save to history    │
                    │  Record metrics     │
                    │  Return response    │
                    └─────────────────────┘
```
