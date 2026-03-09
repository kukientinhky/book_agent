# 🐳 Docker Deployment Guide

## Quick Start

### 1. Prerequisites
- Docker Engine 20.10+
- Docker Compose 2.0+
- OpenRouter API key

### 2. Setup Environment

Copy the example environment file and configure it:

```bash
cp .env.example .env
# Edit .env and add your OPENROUTER_API_KEY
```

### 3. Build and Run

**Option A: Using Docker Compose (Recommended)**

```bash
# Build and start all services
docker-compose up -d

# Check logs
docker-compose logs -f

# Stop services
docker-compose down
```

**Option B: Using Docker directly**

```bash
# Build image
docker build -t bookwise-agent:latest .

# Run backend
docker run -d \
  --name bookwise-backend \
  -p 8058:8058 \
  -v $(pwd)/data:/app/data \
  -e OPENROUTER_API_KEY=your_key_here \
  bookwise-agent:latest

# Run UI
docker run -d \
  --name bookwise-ui \
  -p 8501:8501 \
  -e API_URL=http://localhost:8058 \
  --link bookwise-backend:backend \
  bookwise-agent:latest \
  streamlit run ui/app.py --server.port=8501 --server.address=0.0.0.0
```

### 4. Access the Application

- **Streamlit UI**: http://localhost:8501
- **FastAPI Backend**: http://localhost:8058
- **API Docs**: http://localhost:8058/docs
- **Health Check**: http://localhost:8058/health

## Architecture

```
┌─────────────────────────────────────────┐
│         Docker Compose Stack            │
├─────────────────────────────────────────┤
│                                         │
│  ┌──────────────┐   ┌──────────────┐  │
│  │              │   │              │  │
│  │  Streamlit   │   │   FastAPI    │  │
│  │  UI Service  │◄──┤   Backend    │  │
│  │  :8501       │   │   :8058      │  │
│  │              │   │              │  │
│  └──────────────┘   └──────────────┘  │
│         │                   │          │
│         └───────┬───────────┘          │
│                 │                      │
│         ┌───────▼────────┐            │
│         │  Shared Volume │            │
│         │  /app/data     │            │
│         │  - books.db    │            │
│         │  - chroma_db/  │            │
│         │  - logs/       │            │
│         └────────────────┘            │
│                                         │
└─────────────────────────────────────────┘
```

## Services

### Backend Service (`backend`)
- **Image**: bookwise-agent:latest
- **Port**: 8058
- **Purpose**: FastAPI REST API server
- **Health Check**: `/health` endpoint
- **Dependencies**: SQLite, ChromaDB, OpenRouter API

### UI Service (`ui`)
- **Image**: bookwise-agent:latest (same image)
- **Port**: 8501
- **Purpose**: Streamlit web interface
- **Dependencies**: Backend service (waits for health check)

## Data Persistence

Data is persisted using Docker volumes:

```bash
# View volumes
docker volume ls

# Inspect data volume
docker volume inspect book-agent_data

# Backup data
docker run --rm -v book-agent_data:/data -v $(pwd):/backup \
  alpine tar czf /backup/bookwise-data-backup.tar.gz -C /data .

# Restore data
docker run --rm -v book-agent_data:/data -v $(pwd):/backup \
  alpine sh -c "cd /data && tar xzf /backup/bookwise-data-backup.tar.gz"
```

## Environment Variables

Required:
- `OPENROUTER_API_KEY`: Your OpenRouter API key
- `ADMIN_PASSWORD`: Admin password for file uploads (default: admin123)

Optional:
- `LLM_MODEL`: LLM model to use (default: openai/gpt-4o-mini)
- `EMBEDDING_MODEL`: Embedding model (default: openai/text-embedding-3-small)
- `LOG_LEVEL`: Logging level (default: INFO)
- `MAX_INPUT_LENGTH`: Max input chars (default: 2000)
- `ENABLE_TOXICITY_FILTER`: Enable profanity filter (default: true)
- `ENABLE_TOPIC_RESTRICTION`: Enable topic guardrails (default: true)

## Troubleshooting

### Check service status
```bash
docker-compose ps
```

### View logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f ui
```

### Restart services
```bash
docker-compose restart
```

### Rebuild after code changes
```bash
docker-compose up -d --build
```

### Access container shell
```bash
docker-compose exec backend bash
docker-compose exec ui bash
```

### Check database
```bash
docker-compose exec backend python -c "
import asyncio
from agent.db_utils import get_all_books
async def check():
    books = await get_all_books()
    print(f'Total books: {len(books)}')
asyncio.run(check())
"
```

### Reset everything
```bash
docker-compose down -v  # Removes volumes too
docker-compose up -d --build
```

## Production Deployment

### Security Considerations

1. **Change default passwords**:
   ```bash
   # Generate strong password
   openssl rand -base64 32
   ```

2. **Use environment variables** (never commit `.env`):
   ```bash
   echo ".env" >> .gitignore
   ```

3. **Enable HTTPS** with reverse proxy (Nginx/Traefik):
   ```yaml
   # docker-compose.override.yml
   services:
     nginx:
       image: nginx:alpine
       ports:
         - "80:80"
         - "443:443"
       volumes:
         - ./nginx.conf:/etc/nginx/nginx.conf
         - ./ssl:/etc/nginx/ssl
   ```

4. **Resource limits**:
   ```yaml
   services:
     backend:
       deploy:
         resources:
           limits:
             cpus: '2'
             memory: 2G
   ```

### Monitoring

Add Prometheus/Grafana for monitoring:

```bash
# Add to docker-compose.yml
services:
  prometheus:
    image: prom/prometheus
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
    ports:
      - "9090:9090"
```

## Common Issues

### Issue: "OPENROUTER_API_KEY not set"
**Solution**: Add your API key to `.env` file

### Issue: "Database locked" errors
**Solution**: Ensure only one backend instance is running

### Issue: UI can't connect to backend
**Solution**: Check network connectivity:
```bash
docker-compose exec ui curl http://backend:8058/health
```

### Issue: ChromaDB permission errors
**Solution**: Fix volume permissions:
```bash
docker-compose exec backend chown -R $(id -u):$(id -g) /app/data
```

## Development

For local development with hot reload:

```bash
# Use docker-compose.dev.yml
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

# Or run locally without Docker
python run.py &
streamlit run ui/app.py
```

## CI/CD Integration

Example GitHub Actions workflow:

```yaml
name: Docker Build
on: [push]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Build Docker image
        run: docker build -t bookwise-agent:${{ github.sha }} .
      - name: Run tests
        run: docker run bookwise-agent:${{ github.sha }} pytest
```

## Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [BookWise AI Main README](./README.md)
