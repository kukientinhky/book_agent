# 🚀 Docker Quick Start

## Start the Application (3 steps)

### 1. Environment Setup
```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your OpenRouter API key
# OPENROUTER_API_KEY=your_key_here
```

### 2. Build and Run
```bash
# Build and start all services
docker-compose up -d

# This will:
# - Build the Docker image (if not already built)
# - Start the backend API on port 8058
# - Start the Streamlit UI on port 8501
# - Initialize the database with sample data
```

### 3. Access the Application
- **Web Interface**: http://localhost:8501
- **API Docs**: http://localhost:8058/docs
- **Health Check**: http://localhost:8058/health

## Common Commands

### View logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f ui
```

### Stop services
```bash
docker-compose down
```

### Restart services
```bash
docker-compose restart
```

### Rebuild after code changes
```bash
docker-compose up -d --build
```

### Check service status
```bash
docker-compose ps
```

## First Time Setup

After starting the application for the first time:

1. **Access the web UI** at http://localhost:8501
2. **The database is automatically initialized** with 8 sample Vietnamese books
3. **Start chatting** with the AI about books!

## Adding More Books

### Via Admin Panel (Streamlit UI)
1. Click "Admin Panel" in the sidebar
2. Enter password: `admin123` (change this in .env!)
3. Upload CSV files or paste content
4. Books are automatically indexed for search

### Via API
```bash
curl -X POST http://localhost:8058/admin/upload \
  -H "Content-Type: multipart/form-data" \
  -F "file=@additional_books.csv" \
  -F "password=admin123"
```

### CSV Format
```csv
title,author,genre,description,published_year,publisher,pages,rating,price,tags,isbn,language
"Book Title","Author Name","Fiction","Description here",2023,"Publisher",300,4.5,150000,"tag1,tag2","1234567890","Vietnamese"
```

## Troubleshooting

### Service won't start?
```bash
# Check logs
docker-compose logs backend

# Common issues:
# - OPENROUTER_API_KEY not set in .env
# - Port 8058 or 8501 already in use
```

### Database issues?
```bash
# Reset database (WARNING: deletes all data)
docker-compose down -v
docker-compose up -d
```

### UI can't connect to backend?
```bash
# Check backend health
curl http://localhost:8058/health

# Check if backend is running
docker-compose ps backend
```

## Production Deployment

For production, update these settings in `.env`:

```bash
# Use strong password
ADMIN_PASSWORD=your_strong_password_here

# Set production environment
APP_ENV=production

# Adjust resource limits in docker-compose.yml
```

## Full Documentation

See [DOCKER_GUIDE.md](./DOCKER_GUIDE.md) for comprehensive documentation.
