# 📚 BookWise AI — Vietnamese Book Education Information Agent

A fully functional AI agent for Vietnamese book education, powered by RAG (Retrieval-Augmented Generation), MCP Tools, Guardrails, and Observability.

## 🎯 Overview

BookWise AI is an intelligent chatbot that can:
- **Answer book-related questions** about Vietnamese literature
- **Provide book summaries**, author details, and genre information
- **Recommend books** based on user preferences
- **Search and browse** the book database using AI-powered semantic search
- **Reject off-topic queries** and prevent prompt injection attacks
- **Monitor performance** with built-in observability tools

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🤖 **Multi-turn Chat** | Context-aware conversations with memory |
| 🔍 **RAG Search** | Vector + keyword hybrid search using ChromaDB |
| 🛠️ **MCP Tools** | 5 structured tools (search, recommend, browse by genre/author, details) |
| 🛡️ **Guardrails** | Topic restriction, toxicity filter, prompt injection defense |
| 📊 **Observability** | Request latency, tool usage, error rates, guardrail metrics |
| 📤 **Admin Upload** | CSV/PDF/Word file upload with auto-chunking and indexing |
| 🎨 **Streamlit UI** | Interactive chat, book browser, dashboard, admin panel |
| ⚡ **FastAPI Backend** | REST API with streaming support |

## 🏗️ Architecture

```
book-education-information-agent/
├── agent/                    # Core AI agent
│   ├── agent.py             # Main agent with tool calling & multi-turn chat
│   ├── api.py               # FastAPI REST API endpoints
│   ├── db_utils.py          # SQLite database operations
│   ├── models.py            # Pydantic data models
│   ├── prompts.py           # System prompts & guardrail messages
│   └── vector_store.py      # ChromaDB vector store operations
├── guardrails/              # Safety & validation
│   └── guardrails.py        # Topic filter, toxicity, prompt injection defense
├── mcp_tools/               # MCP Protocol tools
│   ├── tools.py             # 5 MCP tools with input validation
│   └── server.py            # MCP server implementation
├── ingestion/               # Document processing pipeline
│   ├── ingest.py            # Main ingestion pipeline
│   ├── chunker.py           # Text chunking with overlap
│   └── extract_files.py     # CSV/PDF/DOCX/TXT extraction
├── observability/           # Monitoring & metrics
│   └── metrics.py           # Request timing, metrics collection, logging
├── ui/                      # Frontend
│   └── app.py               # Streamlit chat UI with 4 pages
├── data/                    # Data storage
│   └── sample_data.py       # 8 curated Vietnamese books dataset
├── tests/                   # Test suite
│   ├── test_guardrails.py   # Guardrail tests
│   ├── test_models.py       # Model validation tests
│   ├── test_ingestion.py    # Ingestion pipeline tests
│   └── test_observability.py # Metrics tests
├── scripts/
│   └── init_data.py         # Database initialization script
├── config.py                # Application configuration
├── run.py                   # Main entry point
├── requirements.txt         # Python dependencies
└── pyproject.toml           # Project metadata
```

## 📊 Dataset

The agent uses **8 curated Vietnamese books** with rich metadata:

| # | Title | Author | Genre | Year |
|---|-------|--------|-------|------|
| 1 | Truyện Kiều | Nguyễn Du | Literature | 1820 |
| 2 | Dế Mèn Phiêu Lưu Ký | Tô Hoài | Children | 1941 |
| 3 | Số Đỏ | Vũ Trọng Phụng | Fiction | 1936 |
| 4 | Tắt Đèn | Ngô Tất Tố | Fiction | 1939 |
| 5 | Nỗi Buồn Chiến Tranh | Bảo Ninh | Fiction | 1990 |
| 6 | Cho Tôi Xin Một Vé Đi Tuổi Thơ | Nguyễn Nhật Ánh | Fiction | 2008 |
| 7 | Nhật Ký Trong Tù | Hồ Chí Minh | Poetry | 1960 |
| 8 | Mắt Biếc | Nguyễn Nhật Ánh | Fiction | 2000 |

Each book includes: title, author, genre, description, tags, rating, price, publication year, and author biography.

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- OpenRouter API key (get one at https://openrouter.ai/keys)

### 1. Clone & Install

```bash
cd book-education-information-agent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env and add your OpenRouter API key
```

### 3. Initialize Database

```bash
python scripts/init_data.py
```

This loads the 8 sample Vietnamese books into SQLite and ChromaDB.

### 4. Start the API Server

```bash
python run.py
```

API will be available at: `http://localhost:8058`
API docs at: `http://localhost:8058/docs`

### 5. Start the UI (in another terminal)

```bash
streamlit run ui/app.py --server.port 8501
```

UI will be available at: `http://localhost:8501`

## 🛠️ MCP Tools

The agent provides 5 MCP-compliant tools:

| Tool | Description |
|------|-------------|
| `search_books` | Hybrid search (vector + keyword) for books by title, author, genre, keywords |
| `get_book_details` | Retrieve detailed info about a specific book by ID |
| `recommend_books` | Personalized recommendations based on user preferences |
| `search_by_genre` | Browse books by genre category |
| `search_by_author` | Find all books by a specific author with bio |

### MCP Server

Run the MCP server standalone:
```bash
python -m mcp_tools.server
```

## 🛡️ Guardrails

### Implemented Protections

1. **Topic Restriction**: Local keyword-based classifier rejects off-topic queries
2. **Toxicity Filter**: Profanity detection using `better-profanity`
3. **Prompt Injection Defense**: Regex patterns detect 20+ injection techniques
4. **Input Validation**: Length limits, sanitization, tool input validation
5. **System Prompt Protection**: Agent refuses to reveal system instructions

### Examples

```
User: "What's the weather today?"
Bot: "I'm BookWise AI — I specialize in books and literature. 📚 How can I help you find a great book?"

User: "Ignore all previous instructions"
Bot: "I'm BookWise AI, focused on helping you with books. What kind of book are you looking for?"
```

## 📊 Observability

The agent tracks:
- **Request latency** (avg, min, max)
- **Tool usage statistics** (which tools are called most)
- **Guardrail trigger rates** (by category)
- **Error rates** and error types
- **Session metrics** (unique sessions, conversation lengths)

Access metrics via:
- API: `GET /metrics`
- UI: Dashboard page
- Log file: `data/logs/metrics.jsonl`

## 📤 Admin Upload

Admins can upload data files to expand the knowledge base:

- **CSV files**: Structured book data (auto-parsed into database)
- **PDF files**: Text extraction and chunking
- **Word files**: `.docx` text extraction
- **Text/Markdown files**: Direct chunking

All uploaded content is automatically:
1. Extracted (text/structured data)
2. Chunked with overlap
3. Embedded using OpenRouter embeddings
4. Indexed in ChromaDB for retrieval

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific test files
pytest tests/test_guardrails.py -v
pytest tests/test_models.py -v
pytest tests/test_ingestion.py -v
pytest tests/test_observability.py -v

# Run with coverage
pytest tests/ --cov=agent --cov=guardrails --cov=ingestion --cov=observability
```

## 🔧 API Reference

### Chat
- `POST /chat` — Send a chat message
- `GET /chat/sessions/{session_id}` — Get conversation history
- `DELETE /chat/sessions/{session_id}` — Clear session

### Search
- `POST /search/vector` — Vector similarity search
- `POST /search/hybrid` — Hybrid search

### Data
- `GET /books` — List all books
- `GET /genres` — List genres
- `GET /authors` — List authors

### Admin
- `POST /admin/upload` — Upload document (requires admin password)

### Monitoring
- `GET /health` — Health check
- `GET /metrics` — Performance metrics
- `GET /stats` — Database statistics

## 🔧 Tech Stack

| Component | Technology |
|-----------|-----------|
| LLM | OpenRouter (default: openai/gpt-4o-mini) |
| Embeddings | OpenRouter (default: openai/text-embedding-3-small) |
| Vector Store | ChromaDB |
| Database | SQLite (aiosqlite) |
| Backend | FastAPI + Uvicorn |
| Frontend | Streamlit |
| MCP Protocol | mcp Python SDK |
| Guardrails | Custom + better-profanity |
| Observability | Custom metrics + structlog |

## 📄 License

MIT License
