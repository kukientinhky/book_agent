# 📚 BookWise AI — Tổng Quan Dự Án (Verified from Source Code)

> **Tóm tắt chính xác từ source code thực tế + 4 tài liệu**: IMPLEMENTATION_STEPS.md, PROJECT_SUMMARY.md, TECHNICAL_ARCHITECTURE.md, WORKSHOP_FULL_FLOW.md

---

## 1. Dự Án Là Gì?

**BookWise AI** là một AI Agent chatbot hỗ trợ tìm kiếm, khám phá và tìm hiểu về **sách và văn học Việt Nam**. Dự án triển khai đầy đủ 5 trụ cột của một AI Agent production-ready:

| Trụ cột | Công nghệ |
|---|---|
| 🧠 LLM | Pydantic AI Agent + OpenRouter (GPT-4o-mini) |
| 📚 RAG | ChromaDB (vector search) + SQLite (keyword search) → hybrid |
| 🔌 Tools | 7 MCP tools với single-responsibility design |
| 🛡️ Guardrails | 4 lớp bảo vệ (length, injection, toxicity, topic) |
| 📊 Observability | MetricsCollector + JSONL logging + Dashboard |

---

## 2. Tech Stack (Verified)

| Layer | Technology |
|---|---|
| LLM Provider | **OpenRouter** → `openai/gpt-4o-mini` |
| AI Framework | **Pydantic AI** (`Agent` + `MCPServerStdio`) |
| Embeddings | `openai/text-embedding-3-small` via OpenRouter |
| Vector DB | **ChromaDB** (persistent, cosine similarity) |
| Database | **SQLite** (async via `aiosqlite`, sync via `sqlite3`) |
| Backend | **FastAPI** + **Uvicorn** (port 8058, lifespan context manager) |
| Frontend | **Streamlit** (port 8501, 1098 lines) |
| Guardrails | `better-profanity` + 18 regex patterns |
| MCP | `mcp` Python SDK (stdio transport, subprocess) |
| Observability | Custom `MetricsCollector` singleton + `structlog` |
| Xử lý tài liệu | PyPDF2, python-docx, pandas, openpyxl |
| Pydantic AI Model | `OpenAIModel` + `OpenAIProvider` (pointing at OpenRouter) |

---

## 3. Cấu Trúc Thư Mục (Verified)

```
workshop2nocopilotkit/
├── config.py               # 89 lines — Cấu hình (.env, pydantic AI model, pysqlite3 patch)
├── run.py                  # 42 lines — Entry point (uvicorn + setup_logging)
├── agent/                  # 🧠 Core AI Agent
│   ├── agent.py            # ~390 lines — chat() + chat_stream() + Pydantic AI Agent + MCPServerStdio
│   ├── api.py              # ~310 lines — FastAPI (lifespan, /chat with ?stream=true SSE support)
│   ├── models.py           # 200 lines — Pydantic v2 models (Book, Author, Chat, Search...)
│   ├── prompts.py          # 110 lines — System prompt (7 tools listed) + rejection messages
│   ├── db_utils.py         # 489 lines — SQLite CRUD (4 tables, async + sync)
│   └── vector_store.py     # 404 lines — ChromaDB (OpenRouterEmbeddingFunction, search)
├── guardrails/             # 🛡️ Safety & Validation
│   └── guardrails.py       # 343 lines — 4 lớp kiểm tra + validate_tool_input + validate_output
├── ingestion/              # 📥 Data Pipeline
│   ├── extract_files.py    # 190 lines — CSV, PDF, DOCX, TXT extractors
│   ├── chunker.py          # 114 lines — Paragraph + sentence chunking với overlap
│   └── ingest.py           # 151 lines — Pipeline chính (file → DB + ChromaDB)
├── mcp_tools/              # 🔌 MCP Server
│   ├── tools.py            # 676 lines — 7 tool implementations + TOOL_REGISTRY + CoD summarization
│   └── server.py           # 96 lines — MCP server (Server + stdio_server)
├── observability/          # 📊 Metrics & Logging
│   └── metrics.py          # 309 lines — MetricsCollector singleton, RequestTimer, setup_logging
├── data/                   # 📁 Sample data (8 sách, 7 tác giả)
│   └── sample_data.py      # SAMPLE_BOOKS + SAMPLE_AUTHORS
├── scripts/                # 🔧 Utility scripts
│   ├── init_data.py        # Init DB + load sample data + index authors
│   └── generate_test_pdf.py
├── tests/                  # 🧪 Unit tests (guardrails, models, ingestion, observability)
├── frontend/               # 🎨 Next.js 16 + React 19 Frontend
│   └── src/
│       ├── app/
│       │   ├── page.tsx        # Main page — streaming chat, session management, AbortController
│       │   ├── layout.tsx      # Root layout
│       │   └── globals.css     # Full design system (dark theme, amber accents, glassmorphism)
│       ├── components/
│       │   ├── ChatArea.tsx    # Chat messages, file attach, stop button, streaming cursor
│       │   ├── SidebarLeft.tsx # Chat history sidebar (sessions, new chat, delete)
│       │   ├── SidebarRight.tsx# Book detail, observability, RAG status
│       │   └── Header.tsx     # Logo, nav, status pills
│       └── lib/
│           ├── api.ts         # API client (REST + SSE streaming)
│           └── types.ts       # TypeScript interfaces
└── ui/                     # 🎨 Streamlit Frontend (legacy)
    └── app.py              # 1098 lines — 4 trang (Chat, Library, Dashboard, Admin)
```

**Tổng cộng**: ~5,000+ dòng code Python

---

## 4. Kiến Trúc Agent (Verified from `agent/agent.py`)

### Cách Agent hoạt động thực tế

Agent **KHÔNG** dùng class `BookEducationAgent` như tài liệu mô tả. Thực tế:

1. **`MCPServerStdio`** — MCP server chạy như subprocess (`python -m mcp_tools.server`), timeout 30s
2. **`pydantic_ai.Agent`** — khởi tạo 1 lần với `model`, `system_prompt`, `toolsets=[mcp_server]`, `retries=2`
3. **`chat()` function** — async function (không phải method của class)
4. Tools **tự động phát hiện** từ MCP server qua stdio protocol — KHÔNG đăng ký bằng `@tool_plain`

```python
# agent/agent.py — actual code
mcp_server = MCPServerStdio(
    sys.executable,
    args=["-m", "mcp_tools.server"],
    cwd=str(_project_root),
    timeout=30,
)

book_agent = Agent(
    model=config.get_pydantic_ai_model(),
    system_prompt=SYSTEM_PROMPT,
    toolsets=[mcp_server],
    retries=2,
)
```

### Chat Flow thực tế (from `agent/agent.py`, 230 lines)

```
User gửi tin nhắn → POST /chat → chat(request: ChatRequest)
    │
    ├─ 1. sanitize_input()              ← Xóa ký tự điều khiển
    │
    ├─ 2. check_guardrails()            ← 4 lớp kiểm tra
    │     Nếu FAIL → save rejection to DB → return rejection message
    │
    ├─ 3. create_session() + load history (10 messages)
    │     Convert to Pydantic AI format:
    │     - user msgs → ModelRequest(parts=[UserPromptPart])
    │     - assistant msgs → ModelResponse(parts=[TextPart])
    │
    ├─ 4. book_agent.run(user_message, message_history=...)
    │     → Pydantic AI tự động:
    │       - Gọi MCP server qua stdio
    │       - Discover + dispatch tools
    │       - Multi-round tool calling
    │     → Trả về result.output
    │
    ├─ 5. Extract tool usage từ result.all_messages()
    │     - Tìm ToolReturnPart → ghi nhận tools_used
    │     - Parse JSON results → extract sources (metadata)
    │     - Deduplicate sources by book_id/title
    │
    ├─ 6. Save user + assistant messages to DB
    │
    └─ 7. Return ChatResponse
          (message, session_id, sources[:5], tools_used, metadata)
```

---

## 5. 7 MCP Tools (Verified from `mcp_tools/tools.py`, 676 lines)

### TOOL_REGISTRY (line 639-675)

| Tool | Input Model | Mô tả | Returns |
|---|---|---|---|
| `search_books` | `SearchBooksInput` | Hybrid/vector/keyword search, lọc author-bio chunks | Book list (author = tên) |
| `get_book_details` | `GetBookDetailsInput` | Thông tin sách theo ID | Book dict (author = tên) |
| `recommend_books` | `RecommendBooksInput` | Vector search + genre supplement | Book list + recommendation_reason |
| `search_by_genre` | `SearchByGenreInput` | DB query, hỗ trợ Vietnamese genre mapping | Slim book list |
| `search_by_author` | `SearchByAuthorInput` | DB query, book list only | Slim book list (no bio) |
| `get_author_details` | `GetAuthorDetailsInput` | Author bio + `famous_books` (title strings) | `{name, bio, nationality, birth_year, notable_works, famous_books}` |
| `summarize_book` | `SummarizeBookInput` | AI Chain of Density summary (separate LLM call) | `{book_id, title, author, ai_summary}` |

### Quy tắc Single Responsibility

- **Book tools** → trả `author` là tên string, KHÔNG kèm bio
- **`get_author_details`** → tool DUY NHẤT trả bio + `famous_books` (list of title strings)
- **`search_books`** → lọc bỏ `chunk_type=="author_bio"` và `source=="author_database"` từ vector results

### `summarize_book` — AI-Powered (đặc biệt)

- Dùng **Chain of Density technique** với system prompt chuyên biệt (`_SUMMARIZATION_SYSTEM_PROMPT`)
- Fetch book → enrich author info → build XML-tagged prompt → LLM call riêng → strip `<thinking>` tags
- Output: Markdown structure (`### 📖 Title`, Summary, Themes & Significance, Why Read This)

### Vietnamese Genre Mapping

```python
_VIETNAMESE_GENRE_MAP = {
    "tiểu thuyết": "Fiction", "truyện": "Fiction",
    "thơ": "Poetry", "thiếu nhi": "Children",
    "văn học": "Literature", "cổ điển": "Literature",
}
```

---

## 6. RAG Pipeline (Verified)

### Indexing (`vector_store.py` → `add_book_to_vector_store`)
Mỗi sách tạo **2-3 chunks** trong ChromaDB:
- `book_{id}_info` → Title + Author + Genre + Publisher + Year + Language
- `book_{id}_desc` → Book title + author + full description
- `book_{id}_tags` → Genre + Tags + Rating (nếu có tags)

### Custom Embedding Function
```python
class OpenRouterEmbeddingFunction(EmbeddingFunction):
    # Singleton client, lazy initialization
    # Uses OpenRouter API → text-embedding-3-small
```

### Search Functions
- **`vector_search()`** → Cosine similarity + optional genre/author filters, distance→similarity: `score = max(0, 1 - distance)`
- **`hybrid_search()`** → Vector search + second embedding query → merge + deduplicate by `chunk_id` → sort by score

### Ingestion Pipeline (`ingestion/ingest.py`)
```
File → extract_file() → CSV path: insert_book_sync + add_book_to_vector_store
                       → Text path: chunk_text(500, overlap=50) + add_document_chunks
```

---

## 7. Guardrails (Verified from `guardrails/guardrails.py`, 343 lines)

### 4-Layer Pipeline (`check_guardrails()`)

1. **Empty check** → reject empty/whitespace messages
2. **Length** → max 2000 chars (`config.MAX_INPUT_LENGTH`)
3. **Prompt Injection** → 18 regex patterns compiled into `INJECTION_REGEX`
4. **Toxicity** → `better-profanity` (configurable on/off)
5. **Topic Restriction** → keyword classifier:
   - `BOOK_RELATED_KEYWORDS` — 60+ EN+VI terms (sách, tác giả, thể loại, famous authors...)
   - `OFF_TOPIC_INDICATORS` — weather, stocks, cooking, sports, politics, code, math
   - Greetings → always allowed
   - Short messages (≤5 words) → allowed
   - Default → **ALLOW** (agent's system prompt handles edge cases)

### GuardrailResult class
```python
class GuardrailResult:
    def __init__(self, passed, reason=None, category=None, user_message=None)
    def __bool__(self): return self.passed  # Falsy when rejected
```

### Additional Validation
- **`validate_tool_input()`** — checks tool args before execution
- **`validate_output()`** — checks LLM response for system prompt leakage, excessive length, toxic content
- **`get_friendly_error_message()`** — maps category → pre-written friendly rejection

---

## 8. FastAPI API (Verified from `agent/api.py`, 293 lines)

### Lifecycle
- Uses `lifespan` context manager (NOT `@on_event("startup")`)
- Startup: `setup_logging()` → `init_database()` → MCP server managed by Pydantic AI

### Endpoints

| Method | Endpoint | Mục đích |
|---|---|---|
| `POST` | `/chat` | Chat chính → `agent.chat(request)`. Hỗ trợ `?stream=true` → SSE streaming |
| `GET` | `/chat/sessions/{id}` | Lịch sử hội thoại |
| `DELETE` | `/chat/sessions/{id}` | Xóa session |
| `GET` | `/chat/sessions` | Liệt kê tất cả sessions |
| `POST` | `/search/vector` | Tìm kiếm vector |
| `POST` | `/search/hybrid` | Tìm kiếm hybrid |
| `GET` | `/books` | Danh sách sách |
| `GET` | `/genres` | Danh sách thể loại |
| `GET` | `/authors` | Danh sách tác giả |
| `POST` | `/admin/upload` | Upload tài liệu (CSV/PDF/DOCX/TXT, cần admin password) |
| `GET` | `/health` | Health check (DB + vector store + LLM) |
| `GET` | `/metrics` | Metrics hiệu suất |
| `GET` | `/stats` | Thống kê DB & vector |

---

## 9. Observability (Verified from `observability/metrics.py`, 309 lines)

- **`RequestMetrics`** dataclass: request_id, session_id, latency_ms, tools_used, guardrail_triggered, etc.
- **`MetricsCollector`** Singleton: tổng hợp total_requests, error_rate, avg/max/min latency, tool_usage, guardrail_triggers, unique_sessions
- **`_restore_from_log()`** — replay JSONL trên startup → metrics survive restart
- **`RequestTimer`** context manager: auto `perf_counter` timing, auto `record_request()` on exit
- **JSONL persistence**: append-only tại `data/logs/metrics.jsonl`
- **`setup_logging()`**: format `%(asctime)s | %(levelname)-8s | %(name)-30s | %(message)s`, quiet noisy libs

---

## 10. Database (Verified from `agent/db_utils.py`, 489 lines)

### 4 Tables
```sql
authors    (id, name, bio, nationality, birth_year, notable_works, created_at, updated_at)
books      (id, title, author, genre, published_year, publisher, description,
            language, pages, isbn, rating, price, tags, created_at, updated_at)
sessions   (id TEXT PK, user_id, metadata, created_at, updated_at)
messages   (id, session_id FK, role CHECK('user','assistant','system'), content,
            metadata, created_at)
```

### Key Features
- **WAL journal mode** + **foreign_keys ON**
- **Async** (`aiosqlite`) cho API + **Sync** (`sqlite3`) cho scripts
- **Indexes**: `idx_books_author`, `idx_books_genre`, `idx_books_title`, `idx_messages_session`
- **Session management**: `create_session()` (INSERT OR IGNORE), `save_message()`, `get_conversation_history(limit=20)`

---

## 11. UI — Next.js Frontend (Verified)

### Layout: 3-column grid
- **Left Sidebar**: Chat history (session list, new chat, delete session)
- **Center**: Chat area (messages, streaming display, file attach, stop button)
- **Right Sidebar**: Featured book, observability metrics, RAG status, upload zone

### Tính năng Chat Interface

| Tính năng | Mô tả |
|---|---|
| 💬 **Streaming Response** | SSE via `POST /chat?stream=true`, hiển thị text real-time với blinking cursor |
| 📎 **File Attach/Upload** | Attach PDF, CSV, DOCX, TXT files, hiển thị chips with remove |
| ⏹ **Interrupt (Stop)** | AbortController để dừng streaming giữa chừng |
| 📋 **Chat History Sidebar** | Danh sách sessions, switch session, delete session, "New Chat" button |
| 🔄 **Session Management** | Tự động tạo session ID, load history khi switch, persist to backend |
| 📖 **Quick Prompts** | 4 suggestion cards khi chưa có tin nhắn |
| ⚙️ **Tool Indicator** | Hiển thị tools used (expandable badge) |
| 📚 **Book Cards** | Inline book cards từ sources trong response |

### Design System
- **CSS variables**: `--ink: #050814`, `--amber: #c8860a`, `--parchment: #f5f0e8`
- **Fonts**: Playfair Display, DM Mono, Crimson Pro (Google Fonts)
- **Theme**: Dark background + amber accents + glassmorphism cards
- **Animations**: fadeIn, fadeUp, typing dots, blink cursor, pulse-green

---

## 12. Sample Data

- **8 sách Việt Nam**: Truyện Kiều (1820), Dế Mèn Phiêu Lưu Ký (1941), Số Đỏ (1936), Tắt Đèn (1939), Nỗi Buồn Chiến Tranh (1990), Cho Tôi Xin Một Vé Đi Tuổi Thơ (2008), Nhật Ký Trong Tù (1960), Mắt Biếc (2000)
- **7 tác giả**: Nguyễn Du, Tô Hoài, Vũ Trọng Phụng, Ngô Tất Tố, Bảo Ninh, Nguyễn Nhật Ánh, Hồ Chí Minh

---

## 13. Cách Chạy

```bash
# 1. Cài dependencies
pip install -r requirements.txt

# 2. Cấu hình .env (đặt OPENROUTER_API_KEY)
cp .env.example .env

# 3. Khởi tạo database + vector store
python scripts/init_data.py

# 4. Chạy backend (terminal 1)
python run.py                    # → http://localhost:8058

# 5. Chạy frontend (terminal 2)
streamlit run ui/app.py          # → http://localhost:8501
```

---

## 14. Kiến Trúc Tổng Quan

```
┌────────────────────────────────────────────────────────┐
│              Streamlit UI (port 8501)                   │
│   Chat │ Library │ Dashboard │ Admin                   │
└─────────────────────┬──────────────────────────────────┘
                      │ HTTP/JSON
                      ▼
┌────────────────────────────────────────────────────────┐
│             FastAPI Server (port 8058)                  │
│  /chat  /search  /books  /admin/upload  /health        │
│  lifespan manages MCP server + DB init                 │
└─────────────────────┬──────────────────────────────────┘
                      │
           ┌──────────┴──────────┐
           │  Pydantic AI Agent  │
           │  ┌────────────────┐ │
           │  │  Guardrails    │ │ ← check TRƯỚC khi gọi LLM
           │  ├────────────────┤ │
           │  │  book_agent    │ │ ← Agent(model, system_prompt, toolsets)
           │  │  .run()        │ │
           │  ├────────────────┤ │
           │  │  MCPServerStdio│ │ ← subprocess: python -m mcp_tools.server
           │  │  (7 tools)     │ │
           │  ├────────────────┤ │
           │  │  RequestTimer  │ │ ← auto metrics
           │  └────────────────┘ │
           └──────────┬──────────┘
                      │
        ┌─────────────┼─────────────┐
        ▼             ▼             ▼
  ┌──────────┐ ┌───────────┐ ┌───────────┐
  │  SQLite  │ │ ChromaDB  │ │ OpenRouter│
  │ (books,  │ │ (vectors, │ │ (LLM +   │
  │ authors, │ │  chunks,  │ │ embeddings│
  │ sessions,│ │  cosine)  │ │  via API) │
  │ messages)│ │           │ │           │
  └──────────┘ └───────────┘ └───────────┘
```

---

## 15. Điểm Khác Biệt Giữa Code Thực Tế và Tài Liệu

| Tài liệu nói | Code thực tế |
|---|---|
| Class `BookEducationAgent` với methods | Function-based: `chat()` async function, `book_agent` global Agent |
| `@tool_plain` decorators đăng ký tools | Tools discovered từ MCP server qua `MCPServerStdio` subprocess |
| `@app.on_event("startup")` | `lifespan` async context manager |
| CSS `--primary: #6C63FF` | CSS `--primary: #4F46E5` |
| UI 901 lines | UI **1098 lines** |
| System prompt liệt kê 5 tools | System prompt liệt kê **7 tools** (thêm `search_by_author`, `get_author_details`) |
| Manual tool dispatch trong while loop | **Pydantic AI tự động** dispatch qua MCP protocol |
| `result.data` | `result.output` (Pydantic AI API) |
