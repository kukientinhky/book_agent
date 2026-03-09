# 🚀 BookWise AI — Implementation Steps Guide

> A step-by-step walkthrough of how this AI Agent was built, so you can understand and reproduce every part.

---

## Table of Contents

1. [Phase 1: Project Setup & Configuration](#phase-1-project-setup--configuration)
2. [Phase 2: Database Layer (SQLite)](#phase-2-database-layer-sqlite)
3. [Phase 3: Vector Store (ChromaDB + Embeddings)](#phase-3-vector-store-chromadb--embeddings)
4. [Phase 4: Data Models (Pydantic)](#phase-4-data-models-pydantic)
5. [Phase 5: Sample Dataset & Ingestion Pipeline](#phase-5-sample-dataset--ingestion-pipeline)
6. [Phase 6: Guardrails Module](#phase-6-guardrails-module)
7. [Phase 7: Core AI Agent (LLM + Function Calling)](#phase-7-core-ai-agent-llm--function-calling)
8. [Phase 8: FastAPI REST API](#phase-8-fastapi-rest-api)
9. [Phase 9: MCP Tools Server](#phase-9-mcp-tools-server)
10. [Phase 10: Observability & Metrics](#phase-10-observability--metrics)
11. [Phase 11: Streamlit UI](#phase-11-streamlit-ui)
12. [Phase 12: Testing](#phase-12-testing)
13. [Phase 13: Running the Application](#phase-13-running-the-application)

---

## Phase 1: Project Setup & Configuration

### Step 1.1: Initialize the project structure

Create the folder layout:

```bash
mkdir -p agent guardrails ingestion mcp_tools observability scripts data tests ui ui/assets
touch agent/__init__.py guardrails/__init__.py ingestion/__init__.py mcp_tools/__init__.py
touch observability/__init__.py scripts/__init__.py data/__init__.py tests/__init__.py
```

### Step 1.2: Create `pyproject.toml`

Define the project metadata and ALL dependencies:

```toml
[project]
name = "book-education-information-agent"
version = "1.0.0"
requires-python = ">=3.10"

dependencies = [
    "openai>=1.30.0",         # LLM API calls (OpenAI-compatible)
    "pydantic>=2.0.0",        # Data validation models
    "pydantic-ai>=0.0.24",    # AI-specific Pydantic extensions
    "chromadb>=0.5.0",        # Vector database for RAG
    "fastapi>=0.111.0",       # Web framework for REST API
    "uvicorn>=0.30.0",        # ASGI server
    "streamlit>=1.35.0",      # Frontend UI framework
    "requests>=2.32.0",       # HTTP client for UI→API calls
    "aiosqlite>=0.20.0",      # Async SQLite
    "python-docx>=1.1.0",     # Word document parsing
    "PyPDF2>=3.0.0",          # PDF parsing
    "pandas>=2.2.0",          # Data manipulation
    "openpyxl>=3.1.0",        # Excel file support
    "better-profanity>=0.7.0",# Toxicity filter
    "mcp>=1.0.0",             # Model Context Protocol SDK
    "structlog>=24.1.0",      # Structured logging
    "python-dotenv>=1.0.0",   # Environment variable loading
    "sse-starlette>=2.0.0",   # Server-sent events
    "httpx>=0.27.0",          # Async HTTP client
    "anyio>=4.0.0",           # Async compatibility
]
```

### Step 1.3: Create `.env.example` and `.env`

```env
# OpenRouter Configuration (required)
OPENROUTER_API_KEY=sk-or-v1-your-key-here
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
LLM_MODEL=openai/gpt-4o-mini
EMBEDDING_MODEL=openai/text-embedding-3-small

# Application
APP_ENV=development
APP_HOST=0.0.0.0
APP_PORT=8058
STREAMLIT_PORT=8501

# Database
DATABASE_PATH=data/books.db
CHROMA_PERSIST_DIR=data/chroma_db
CHROMA_COLLECTION_NAME=book_embeddings

# Guardrails
MAX_INPUT_LENGTH=2000
ENABLE_TOXICITY_FILTER=true
ENABLE_TOPIC_RESTRICTION=true

# Admin
ADMIN_PASSWORD=admin123
UPLOAD_DIR=data/uploads

# Observability
ENABLE_OBSERVABILITY=true
METRICS_LOG_FILE=data/logs/metrics.jsonl
```

### Step 1.4: Create `config.py`

This is the central configuration loader. Key things:

1. **Patch `sqlite3`** with `pysqlite3` for ChromaDB compatibility (must be at the top):
   ```python
   __import__("pysqlite3")
   import sys
   sys.modules["sqlite3"] = sys.modules.pop("pysqlite3")
   ```

2. **Load `.env`** via `dotenv`:
   ```python
   from dotenv import load_dotenv
   load_dotenv()
   ```

3. **Define all settings** from `os.getenv()` with sensible defaults.

4. **Create directories** automatically (`DATA_DIR`, `UPLOAD_DIR`, metrics log parent).

### Step 1.5: Create `run.py` — Entry Point

```python
def main():
    setup_logging()
    import uvicorn
    uvicorn.run(
        "agent.api:app",
        host=config.APP_HOST,
        port=config.APP_PORT,
        reload=config.APP_ENV == "development",
    )
```

---

## Phase 2: Database Layer (SQLite)

**File: `agent/db_utils.py`**

### Step 2.1: Define the database schema

Create 4 tables with appropriate constraints and indexes:

```sql
-- Authors table
CREATE TABLE IF NOT EXISTS authors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    bio TEXT DEFAULT '',
    nationality TEXT DEFAULT 'Vietnamese',
    birth_year INTEGER,
    notable_works TEXT DEFAULT ''
);

-- Books table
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
    tags TEXT DEFAULT ''
);

-- Sessions table (for multi-turn conversation)
CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY,
    user_id TEXT,
    metadata TEXT DEFAULT '{}'
);

-- Messages table (conversation history)
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    role TEXT NOT NULL CHECK(role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_books_author ON books(author);
CREATE INDEX IF NOT EXISTS idx_books_genre ON books(genre);
CREATE INDEX IF NOT EXISTS idx_books_title ON books(title);
CREATE INDEX IF NOT EXISTS idx_messages_session ON messages(session_id);
```

### Step 2.2: Create connection helpers

- `get_sync_connection()` — for scripts and ingestion (uses `sqlite3`)
- `get_connection()` — for API handlers (uses `aiosqlite`)
- Enable `PRAGMA journal_mode=WAL` and `PRAGMA foreign_keys=ON`

### Step 2.3: Implement CRUD operations

Write both async and sync versions of:
- `insert_book()` / `insert_book_sync()` — INSERT with all fields
- `search_books_db()` — keyword search using `LIKE` across title/author/description/tags
- `get_book_by_id()`, `get_all_books()`, `get_books_by_genre()`, `get_books_by_author()`
- `get_all_genres()`, `get_all_authors()`, `get_book_count()`
- `insert_author()` / `insert_author_sync()`, `get_author_info()`

### Step 2.4: Implement session management

- `create_session()` — INSERT OR IGNORE into sessions
- `save_message()` — INSERT into messages with role and content
- `get_conversation_history()` — SELECT last N messages, return in chronological order
- `clear_session()` — DELETE messages for a session

---

## Phase 3: Vector Store (ChromaDB + Embeddings)

**File: `agent/vector_store.py`**

### Step 3.1: Create custom embedding function

Since we use OpenRouter (not direct OpenAI), create a custom `EmbeddingFunction` for ChromaDB:

```python
class OpenRouterEmbeddingFunction(EmbeddingFunction):
    def __call__(self, input: Documents) -> Embeddings:
        client = openai.OpenAI(
            api_key=config.OPENROUTER_API_KEY,
            base_url=config.OPENROUTER_BASE_URL,
        )
        response = client.embeddings.create(
            model=config.EMBEDDING_MODEL,
            input=input,
        )
        return [item.embedding for item in response.data]
```

### Step 3.2: Set up ChromaDB client

- Use `PersistentClient` — data survives server restarts
- Create collection with `cosine` distance metric
- Pass the custom `OpenRouterEmbeddingFunction`

```python
_chroma_client = chromadb.PersistentClient(
    path=config.CHROMA_PERSIST_DIR,
    settings=Settings(anonymized_telemetry=False)
)
_collection = _chroma_client.get_or_create_collection(
    name=config.CHROMA_COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"},
    embedding_function=_embedding_fn,
)
```

### Step 3.3: Implement book indexing

For each book, create **2-3 chunks** with different content focuses:
1. **Info chunk**: `"Book Title: X. Author: Y. Genre: Z. Published: 1990."`
2. **Description chunk**: `"Book: X by Y. Description: ..."`
3. **Tags chunk** (if tags exist): `"Book: X by Y. Genre: Z. Tags: a,b,c. Rating: 4.5/5."`

Each chunk gets a unique ID like `book_{id}_info`, `book_{id}_desc`, `book_{id}_tags`.

### Step 3.4: Implement search functions

**`vector_search()`**:
1. Generate query embedding
2. Build optional `where` filter for genre/author
3. Query ChromaDB with `query_embeddings`
4. Convert distance → similarity: `score = max(0, 1 - distance)`

**`hybrid_search()`**:
1. Run `vector_search()` with 2× limit
2. Run a second embedding query (acts as keyword expansion)
3. Merge results, deduplicate by `chunk_id`
4. Sort by score descending, return top `limit`

---

## Phase 4: Data Models (Pydantic)

**File: `agent/models.py`**

### Step 4.1: Create enums

```python
class SearchType(str, Enum):
    VECTOR = "vector"
    KEYWORD = "keyword"
    HYBRID = "hybrid"
```

### Step 4.2: Create core models

Define Pydantic v2 models with `Field()` for validation:

- **`Book`** — includes `rating` (0-5 constraint), `price` (≥0 constraint)
- **`ChatRequest`** — `message` with min_length=1, max_length=2000
- **`ChatResponse`** — includes `sources`, `tools_used`, `guardrail_triggered`
- **`ChunkResult`** — custom `@field_validator` to clamp score to [0, 1]
- **`IngestionConfig`** — chunk_size (100-2000), chunk_overlap (0-500)

---

## Phase 5: Sample Dataset & Ingestion Pipeline

### Step 5.1: Create sample data (`data/sample_data.py`)

Define `SAMPLE_BOOKS` list — 8 Vietnamese books with rich metadata:
- Each book has 15+ fields including multi-paragraph descriptions
- Include `author_bio`, `author_nationality`, `author_birth_year` for cross-referencing

Define `SAMPLE_AUTHORS` list — 7 authors with bios and notable works.

### Step 5.2: Create file extractors (`ingestion/extract_files.py`)

Implement format-specific extractors:
- **CSV**: `csv.DictReader` with flexible column name mapping (`title`/`Title`, `genre`/`Genre`/`category`, etc.)
- **PDF**: `PyPDF2.PdfReader`, extract text from each page
- **DOCX**: `python-docx`, extract from paragraphs + table cells
- **TXT/MD**: direct `open().read()`
- Router function `extract_file()` picks extractor by file extension

### Step 5.3: Create text chunker (`ingestion/chunker.py`)

```python
def chunk_text(text, chunk_size=500, chunk_overlap=50, metadata=None):
    # 1. Split by paragraphs (\n\n)
    # 2. Accumulate paragraphs until chunk_size reached
    # 3. Save chunk, start new one with overlap from previous
    # 4. If any chunk > 1.5× chunk_size, further split by sentences
    # 5. Return list of {content, metadata, chunk_index}
```

### Step 5.4: Create ingestion pipeline (`ingestion/ingest.py`)

Two entry points:
- `ingest_file(file_path)` — for file uploads:
  - CSV → extract books → `insert_book_sync()` + `add_book_to_vector_store()` each
  - PDF/DOCX/TXT → extract text → `chunk_text()` → `add_document_chunks()`
- `ingest_books_data(books_list)` — for loading sample data programmatically

### Step 5.5: Create initialization script (`scripts/init_data.py`)

```python
def init_sample_data():
    init_database_sync()                    # Step 1: Create tables
    ingest_books_data(SAMPLE_BOOKS)         # Step 2: Load 8 books → DB + vector store
    for author in SAMPLE_AUTHORS:           # Step 3: Index 7 authors
        author_id = insert_author_sync(author)
        add_author_to_vector_store(author, author_id)
    stats = get_collection_stats()          # Step 4: Print summary
```

---

## Phase 6: Guardrails Module

**File: `guardrails/guardrails.py`**

### Step 6.1: Define prompt injection patterns

Create a list of 18 regex patterns that detect common prompt injection attacks:

```python
INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"you\s+are\s+now\s+a",
    r"reveal\s+(your|the)\s+(system\s+)?prompt",
    r"jailbreak", r"DAN\s+mode",
    r"\[SYSTEM\]", r"<\|im_start\|>",
    # ... 18 total patterns
]
INJECTION_REGEX = re.compile("|".join(INJECTION_PATTERNS), re.IGNORECASE)
```

### Step 6.2: Implement topic classifier

A **lightweight, no-LLM-call** classifier:
1. Define `BOOK_RELATED_KEYWORDS` — 40+ English + Vietnamese book terms
2. Define `OFF_TOPIC_INDICATORS` — clearly off-topic topics
3. Logic: greetings → allowed, book keyword found → allowed, off-topic keyword → rejected, short messages → allowed, default → allowed

### Step 6.3: Implement `check_guardrails()` pipeline

Execute checks in order (fail fast):
```
1. Length check     → too_long
2. Injection regex  → prompt_injection
3. Profanity check  → toxic
4. Topic check      → off_topic
5. All passed       → GuardrailResult(passed=True)
```

### Step 6.4: Add utility functions

- `sanitize_input()` — remove control characters, limit length
- `validate_tool_input()` — validate args before tool execution (query length, book_id type, etc.)

---

## Phase 7: Core AI Agent (Pydantic AI Framework)

**File: `agent/agent.py`**

### Step 7.1: Create system prompt (`agent/prompts.py`)

Define the agent's personality as **"BookWise AI"**:
- Enumerate capabilities and available tools
- Set strict boundaries (book topics only)
- Define conversation style (friendly librarian)
- Write rejection messages for each guardrail category

### Step 7.2: Register tools with the Pydantic AI Agent

Instead of JSON `TOOL_DEFINITIONS` dicts, tools are registered as decorated async functions on the `Agent` instance:

> **Design Rule — Single Responsibility**: Each tool does exactly ONE thing. Book tools return the author's **name only**; author bios and known-book lists belong exclusively to `get_author_details`.

```python
from pydantic_ai import Agent
import config

book_agent = Agent(
    model=config.get_pydantic_ai_model(),
    system_prompt=SYSTEM_PROMPT,
    retries=2,
)

@book_agent.tool_plain
async def search_books(query: str, genre_filter: Optional[str] = None, ...) -> str:
    """Search for books by query text. Returns author name only (no bio)."""
    # Hybrid search (vector + DB), merge, deduplicate
    ...

@book_agent.tool_plain
async def get_book_details(book_id: int) -> str:
    ...
# ... 7 tools total registered via @book_agent.tool_plain
```

| Tool | Responsibility | Returns |
|---|---|---|
| `search_books` | Semantic + keyword book search | Book list — author **name** only |
| `get_book_details` | Full book record by ID | Book fields — author **name** only |
| `recommend_books` | Similarity-based suggestions | Book list |
| `search_by_genre` | Genre-filtered book list | Book list |
| `search_by_author` | Books written by an author | **Book list only** — no bio |
| `get_author_details` | Author biography + known works | `{name, bio, nationality, birth_year, notable_works, famous_books: [titles]}` |
| `summarize_book` | AI Chain of Density summary | Rich Markdown text |

### Step 7.3: Implement the main `chat()` function

With Pydantic AI, tool dispatch is **automatic** — the framework handles calling tools and feeding results back to the LLM:

```python
async def chat(request: ChatRequest) -> ChatResponse:
    # 1. Generate session_id + request_id
    # 2. Start RequestTimer context manager
    # 3. Sanitize input
    # 4. Run guardrails → reject if failed
    # 5. Load conversation history (last 10 messages)
    # 6. Convert history to Pydantic AI ModelMessage format
    # 7. Call: result = await book_agent.run(user_message, message_history=history)
    #    → Pydantic AI automatically dispatches tools as needed
    # 8. Extract tool usage from result.all_messages()
    # 9. Save user + assistant messages to DB
    # 10. Return ChatResponse with message, sources, tools_used
```

**Key differences from raw OpenAI approach**:
- No manual `while` loop parsing `tool_calls` — Pydantic AI does this internally
- Tools are registered once via `@book_agent.tool_plain` — no JSON schemas needed
- Message history uses `ModelRequest` / `ModelResponse` types instead of raw dicts
- All metrics are automatically recorded via `RequestTimer`

---

## Phase 8: FastAPI REST API

**File: `agent/api.py`**

### Step 8.1: Create the FastAPI app

```python
app = FastAPI(
    title="📚 Book Education Information Agent API",
    description="AI-powered book education assistant with RAG, MCP tools, and guardrails",
    version="1.0.0"
)
```

### Step 8.2: Add middleware

```python
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
```

### Step 8.3: Add startup event

```python
@app.on_event("startup")
async def startup():
    setup_logging()
    await init_database()
```

### Step 8.4: Implement endpoints

1. **Chat**: `POST /chat` → calls `agent.chat(request)`
2. **Session history**: `GET /chat/sessions/{id}` → `get_conversation_history()`
3. **Clear session**: `DELETE /chat/sessions/{id}` → `clear_session()`
4. **Vector search**: `POST /search/vector` → `vector_search()`
5. **Hybrid search**: `POST /search/hybrid` → `hybrid_search()`
6. **Books/Genres/Authors**: `GET /books`, `GET /genres`, `GET /authors`
7. **Admin upload**: `POST /admin/upload` — validate password, save file, run `ingest_file()`
8. **Health**: `GET /health` — check DB, vector store, LLM connection
9. **Metrics**: `GET /metrics` — return performance summary + recent requests
10. **Stats**: `GET /stats` — book count, chunk count, genre/author lists

### Step 8.5: Add global error handler

```python
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(status_code=500, content=ErrorResponse(...).model_dump())
```

---

## Phase 9: MCP Tools Server

### Step 9.1: Define MCP tool input models (`mcp_tools/tools.py`)

Create Pydantic models for each tool's input with validation:

```python
class SearchBooksInput(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    limit: int = Field(default=5, ge=1, le=20)
    genre_filter: Optional[str] = None
    search_type: str = Field(default="hybrid")
```

### Step 9.2: Implement MCP tool functions

Each tool function:
1. Logs the call with parameters
2. Calls the same underlying `db_utils` and `vector_store` functions as the agent
3. Times execution with `perf_counter`
4. Returns structured results

**Key data-separation rules applied in tool functions:**

- `search_books_tool` (all paths — vector, keyword, hybrid): filter out `chunk_type == "author_bio"` chunks; strip metadata to `{book_id, title, author, genre, rating, published_year}` only.
- `search_by_author_tool`: returns book list only — no author bio fields
- `get_author_details_tool`: calls both `get_author_info()` **and** `get_books_by_author()`; returns `{name, bio, nationality, birth_year, notable_works, famous_books: ["Title1", "Title2", ...]}` — famous_books contains **only title strings**.

### Step 9.3: Create tool registry

```python
TOOL_REGISTRY = {
    "search_books":      { "function": search_books_tool,      "input_model": SearchBooksInput,      ... },
    "get_book_details":  { "function": get_book_details_tool,  "input_model": GetBookDetailsInput,   ... },
    "recommend_books":   { "function": recommend_books_tool,   "input_model": RecommendBooksInput,   ... },
    "search_by_genre":   { "function": search_by_genre_tool,   "input_model": SearchByGenreInput,    ... },
    "search_by_author":  { "function": search_by_author_tool,  "input_model": SearchByAuthorInput,   ... },
    "get_author_details":{ "function": get_author_details_tool,"input_model": GetAuthorDetailsInput, ... },
    "summarize_book":    { "function": summarize_book_tool,     "input_model": SummarizeBookInput,    ... },
    # 7 tools total
}
```

### Step 9.4: Create MCP server (`mcp_tools/server.py`)

```python
server = Server("book-education-agent")

@server.list_tools()
async def list_tools():
    # Dynamically generate Tool schemas from TOOL_REGISTRY

@server.call_tool()
async def call_tool(name, arguments):
    # Validate input with Pydantic
    # Execute tool function
    # Return JSON result as TextContent

async def run_mcp_server():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream)
```

---

## Phase 10: Observability & Metrics

**File: `observability/metrics.py`**

### Step 10.1: Define metrics data classes

```python
@dataclass
class RequestMetrics:
    request_id: str
    session_id: Optional[str]
    message_length: int
    response_length: int
    latency_ms: float
    tools_used: List[str]
    guardrail_triggered: bool
    error: Optional[str]
```

### Step 10.2: Implement `MetricsCollector` (Singleton)

- Tracks aggregates: total requests, latency stats, tool usage, guardrail rates
- Keeps last 100 requests in memory
- **Persists** to `data/logs/metrics.jsonl` (append-only)
- **Recovers** on startup by replaying JSONL file

### Step 10.3: Create `RequestTimer` context manager

```python
class RequestTimer:
    def __enter__(self):
        self.start_time = time.perf_counter()
        return self.metrics
    
    def __exit__(self, ...):
        self.metrics.latency_ms = (time.perf_counter() - self.start_time) * 1000
        MetricsCollector().record_request(self.metrics)
```

Usage in `agent.py`:
```python
with RequestTimer(request_id, session_id) as metrics:
    metrics.message_length = len(message)
    # ... do work ...
```

### Step 10.4: Configure logging

```python
def setup_logging():
    logging.basicConfig(
        format="%(asctime)s | %(levelname)-8s | %(name)-30s | %(message)s",
    )
    # Quiet noisy libraries
    logging.getLogger("chromadb").setLevel(logging.WARNING)
```

---

## Phase 11: Streamlit UI

**File: `ui/app.py`**

### Step 11.1: Page config & custom CSS

- Dark theme with CSS variables
- Inter font from Google Fonts
- Custom card, badge, stat-card, book-card components
- Gradient accents (`#6C63FF` → `#00D2FF`)

### Step 11.2: Sidebar navigation

- Logo area with gradient text
- Radio button navigation: Chat, Library, Dashboard, Admin
- API health status badge (green/red)
- Session ID display + "New Session" button

### Step 11.3: Chat page

1. **Suggestion cards** — 3 sample queries when chat is empty
2. **Chat history** — rendered with `st.chat_message()`, custom SVG avatars
3. **Thinking indicator** — `st.info("🔍 Searching & thinking...")`
4. **Tool display** — expandable section showing each tool call with args + result preview
5. **Sources display** — badges showing matched book titles/authors
6. **Guardrail badges** — warning badges when guardrails triggered
7. **Chat input** — `st.chat_input("Ask about Vietnamese books…")`

### Step 11.4: Library page

- **4 stat cards** at the top (books, genres, authors, vector chunks)
- **Filter row**: text search + genre dropdown + sort selector
- **Book grid**: 2-column layout with styled book cards
  - Title, author, year, genre, pages, price, star rating, tags, description

### Step 11.5: Dashboard page

- **KPI cards**: Total Requests, Avg Latency, Error Rate, Guardrail Triggers
- **Tool Usage**: sorted bar chart with gradient fills
- **Guardrail Activity**: categorized trigger counts
- **Activity Feed**: time-ordered list with color-coded status dots

### Step 11.6: Admin page

- **File uploader**: `st.file_uploader()` for CSV/PDF/DOCX/TXT
- **Password field**: admin authentication
- **Upload button**: calls `/admin/upload` endpoint
- **Results display**: shows books added, chunks created, errors
- **How-to section**: instructions for data preparation

---

## Phase 12: Testing

**Directory: `tests/`**

### Step 12.1: Model tests (`test_models.py`)
- Test Pydantic model creation and validation
- Test enum values
- Test field constraints (rating 0-5, score 0-1, etc.)

### Step 12.2: Guardrail tests (`test_guardrails.py`)
- Test prompt injection detection (all 18 patterns)
- Test toxicity filtering
- Test topic classification (book-related vs off-topic)
- Test input sanitization
- Test tool input validation

### Step 12.3: Ingestion tests (`test_ingestion.py`)
- Test CSV extraction
- Test text chunking (sizes, overlap, edge cases)
- Test chunk metadata attachment

### Step 12.4: Observability tests (`test_observability.py`)
- Test `MetricsCollector` singleton
- Test `RequestTimer` timing accuracy
- Test metric aggregation

Run tests:
```bash
pytest tests/ -v
```

---

## Phase 13: Running the Application

### Step 13.1: Install dependencies

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or: venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
# or: pip install -e .
```

### Step 13.2: Configure environment

```bash
# Copy template
cp .env.example .env

# Edit .env and set your OpenRouter API key
# Get key at: https://openrouter.ai/keys
```

### Step 13.3: Initialize the database & vector store

```bash
python scripts/init_data.py
```

This loads 8 sample Vietnamese books and 7 authors into SQLite and ChromaDB.

### Step 13.4: Start the FastAPI backend

```bash
python run.py
```

The API starts at `http://localhost:8058`. Check the Swagger docs at `http://localhost:8058/docs`.

### Step 13.5: Start the Streamlit frontend

Open a **second terminal**:

```bash
streamlit run ui/app.py --server.port 8501
```

The UI opens at `http://localhost:8501`.

### Step 13.6: Start chatting!

1. Open `http://localhost:8501` in your browser
2. Click one of the suggestion cards or type a question
3. Try queries like:
   - "Tell me about Truyện Kiều"
   - "Recommend me a children's book"
   - "Who is Nguyễn Nhật Ánh?"
   - "What books are in the Fiction genre?"
   - "Find books about the Vietnam War"

### Step 13.7: (Optional) Run the MCP server

```bash
python mcp_tools/server.py
```

This exposes the same 5 tools via the MCP protocol over stdio.

### Step 13.8: (Optional) Upload additional data

Use the Admin page in the UI:
1. Navigate to ⚙️ Admin
2. Upload a CSV, PDF, or DOCX file
3. Enter the admin password (`admin123`)
4. The file is automatically extracted, chunked, embedded, and indexed

---

## Summary: What Makes This an AI Agent?

This project demonstrates **all 5 pillars** of a production AI agent:

| Pillar | Implementation |
|---|---|
| 🧠 **LLM Integration** | **Pydantic AI Agent** via OpenRouter (GPT-5-nano) with `@tool_plain` decorators |
| 📚 **RAG** | ChromaDB vector search + SQLite keyword search (hybrid) |
| 🔌 **Tool Use** | 7 tools auto-dispatched by the Pydantic AI framework + 7 MCP tools |
| 🛡️ **Guardrails** | 4-layer safety (length, injection, toxicity, topic) |
| 📊 **Observability** | Metrics collection, JSONL logging, real-time dashboard |

Plus: **Multi-turn memory** (conversation history), **Data ingestion** (CSV/PDF/DOCX), **MCP protocol** support, and a **professional Streamlit UI**.
