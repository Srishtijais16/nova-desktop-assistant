# Running Jarvis — Local & Docker Guide

A complete guide to get **Jarvis Assistant** up and running on your machine, both
as a local development setup and as a containerized Docker deployment.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Quick Start — Docker](#quick-start--docker)
3. [Local Development Setup](#local-development-setup)
4. [Configuration](#configuration)
5. [Running the Application](#running-the-application)
6. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### System Requirements

- **OS**: Linux, macOS, or Windows (WSL2 recommended for Windows)
- **Python 3.10+** (local setup only)
- **Node.js 18+** (local setup only)
- **Docker & Docker Compose** (for containerized deployment)
- **Groq API Key** (free tier available at https://console.groq.com)

### Install Docker

**macOS/Linux:**
```bash
# Using homebrew (macOS)
brew install docker docker-compose

# Or follow official Docker documentation
# https://docs.docker.com/get-docker/
```

**Windows:**
- Install [Docker Desktop for Windows](https://docs.docker.com/desktop/install/windows-install/)
- Enable WSL2 backend in Docker Desktop settings

**Linux:**
```bash
# Ubuntu/Debian
sudo apt-get install docker.io docker-compose

# Fedora
sudo dnf install docker docker-compose

# Start Docker daemon
sudo systemctl start docker
sudo usermod -aG docker $USER  # Run Docker without sudo
```

---

## Quick Start — Docker

The fastest way to get Jarvis running is with Docker Compose.

### 1. Clone the repository

```bash
cd /path/to/jarvis
```

### 2. Configure environment

```bash
cp .env.example .env
```

Then edit `.env` and add your Groq API key:

```bash
# .env
GROQ_API_KEY=your_actual_groq_api_key_here
# (get one for free at https://console.groq.com)
```

Other settings you may want to adjust:

```env
# Browser to use for web automation (default = system default)
DEFAULT_BROWSER=firefox          # or: chrome, default

# VS Code path (auto-detected by default)
VSCODE_PATH=code

# Projects directory
PROJECTS_DIR=/home/username/projects  # adjust to your home dir

# Search paths for file operations
SEARCH_PATHS=/home/username/Documents,/home/username/Downloads

# Server
HOST=0.0.0.0
PORT=8000
FRONTEND_PORT=3000

# Logging
LOG_LEVEL=INFO
```

### 3. Build and run with Docker Compose

```bash
# Build images (one-time)
docker compose build

# Start services
docker compose up
```

**First run may take 2-3 minutes** as Docker downloads base images and installs dependencies.

Once you see:
```
jarvis-frontend  | ... server is running at:
```

The application is ready. Open your browser to:

```
http://localhost:3000
```

### 4. Stop the services

```bash
# Graceful stop
docker compose down

# Stop and remove volumes (clears persistent data)
docker compose down -v
```

---

## Local Development Setup

For local development (without Docker), set up Python and Node.js environments.

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/jarvis.git
cd jarvis
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env with your settings (same as Docker guide above)
```

### 3. Setup backend (Python)

**Create Conda environment:**

```bash
# Using conda (recommended for audio libraries)
conda create -n jarvis python=3.10
conda activate jarvis

# Install dependencies
cd backend
pip install -r requirements.txt
pip install -r requirements-voice.txt   # Optional: for voice features
```

**Or using venv:**

```bash
python3.10 -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate

cd backend
pip install -r requirements.txt
pip install -r requirements-voice.txt
```

### 4. Setup frontend (Node.js)

```bash
cd frontend
npm install          # Install dependencies
npm run dev          # Start dev server (runs on http://localhost:5173)
# Or: npm run build && npm run preview  # Production build
```

### 5. Run backend

**In a separate terminal:**

```bash
cd /path/to/jarvis
export PYTHONPATH=$(pwd)    # On Windows: set PYTHONPATH=%cd%
python backend/main.py
```

Backend will start on `http://localhost:8000`.

**Verify it's running:**

```bash
curl http://localhost:8000/health
# Should return: {"status": "healthy", "services": {...}}
```

### 6. Access the application

Frontend dev server: `http://localhost:5173`
(automatically proxies API calls to `http://localhost:8000`)

---

## Configuration

### Environment Variables Reference

| Variable | Required | Default | Notes |
|----------|----------|---------|-------|
| `GROQ_API_KEY` | Yes | (none) | Get free key at https://console.groq.com |
| `GROQ_MODEL` | No | `llama-3.3-70b-versatile` | Groq model ID |
| `HOST` | No | `0.0.0.0` | Bind address |
| `PORT` | No | `8000` | Backend server port |
| `FRONTEND_PORT` | No | `3000` | Frontend port (Docker only) |
| `DEFAULT_BROWSER` | No | `default` | `firefox`, `chrome`, or `default` (system) |
| `VSCODE_PATH` | No | (auto-detected) | Path to VS Code binary |
| `PROJECTS_DIR` | No | `~/projects` | Where to create new projects |
| `SEARCH_PATHS` | No | `~/Documents,~/Downloads` | Comma-separated paths to search |
| `LOG_LEVEL` | No | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR` |
| `CALENDAR_STORAGE` | No | `~/jarvis/data/calendar.db` | SQLite calendar database path |
| `SPEAKER_MODEL_PATH` | No | `~/jarvis/models/voice_models` | Voice model directory |

### .env File Example

```env
# ========== REQUIRED ==========
GROQ_API_KEY=gsk_your_actual_api_key_here

# ========== Backend ==========
HOST=0.0.0.0
PORT=8000
GROQ_MODEL=llama-3.3-70b-versatile
LOG_LEVEL=INFO

# ========== Frontend ==========
FRONTEND_PORT=3000

# ========== Automation ==========
DEFAULT_BROWSER=default
VSCODE_PATH=code

# ========== Paths ==========
PROJECTS_DIR=/home/siddharth/projects
SEARCH_PATHS=/home/siddharth/Documents,/home/siddharth/Downloads
CALENDAR_STORAGE=.local/share/jarvis/calendar.db
SPEAKER_MODEL_PATH=models/voice_models

# ========== Features ==========
ENABLE_SPEAKER_RECOGNITION=false
MAX_HISTORY_LENGTH=50
```

---

## Running the Application

### Docker Compose

```bash
# Start all services (frontend + backend)
docker compose up

# Or run in background
docker compose up -d
docker compose logs -f          # View logs

# Stop services
docker compose down
docker compose down -v          # And remove volumes

# Rebuild images (if code changes)
docker compose up --build
```

### Local Development

**Terminal 1 — Backend:**
```bash
cd /path/to/jarvis
export PYTHONPATH=$(pwd)
python backend/main.py
```

**Terminal 2 — Frontend:**
```bash
cd /path/to/jarvis/frontend
npm run dev
```

Open browser to: `http://localhost:5173`

### Useful Commands

```bash
# View backend logs (Docker)
docker compose logs -f backend

# View frontend logs (Docker)
docker compose logs -f frontend

# Check service status
docker compose ps

# Restart a service
docker compose restart backend

# Execute command in running container
docker compose exec backend python -c "print('hello')"

# View resource usage
docker stats
```

---

## Docker Image Details

### Backend Image

**Base:** `python:3.10-slim`
**Size:** ~350 MB (multi-stage build)
**User:** Non-root `jarvis` user
**Port:** 8000
**Health Check:** Every 30s, `curl http://localhost:8000/health`

### Frontend Image

**Base:** `nginx:1.25-alpine`
**Size:** ~50 MB (production build only)
**Port:** 80
**Build:** Node 20 multi-stage → nginx
**Health Check:** Every 30s, `wget http://localhost/`

### Docker Compose Network

```
┌──────────────────────────────────────┐
│   Docker Compose Network             │
├──────────────────────────────────────┤
│                                      │
│  ┌──────────────┐  ┌──────────────┐ │
│  │   Frontend   │  │   Backend    │ │
│  │ nginx:80     │→→│ FastAPI:8000 │ │
│  │ (port 3000)  │  │              │ │
│  └──────────────┘  └──────────────┘ │
│                                      │
│  Network: jarvis-net                 │
│  Driver: bridge                      │
└──────────────────────────────────────┘
```

The nginx proxy (frontend) automatically routes:
- `/` → SPA (React Vite build)
- `/api/` → Backend REST API
- `/ws` → WebSocket (real-time)

---

## Troubleshooting

### Docker Issues

**"Cannot connect to Docker daemon"**
```bash
# Start Docker service
sudo systemctl start docker        # Linux
open -a Docker                     # macOS
# Or start Docker Desktop manually on Windows
```

**"Port 3000 already in use"**
```bash
# Change FRONTEND_PORT in .env
echo "FRONTEND_PORT=8080" >> .env

# Or kill the process using the port
sudo lsof -ti :3000 | xargs kill -9   # Linux/macOS
```

**"Backend health check failing"**
```bash
# Check backend logs
docker compose logs backend

# The backend takes ~10s to start on first run
# Health check will retry, so wait a moment
docker compose ps          # See health status
```

**WebSocket connection refused**
```bash
# Ensure frontend is proxying correctly
# Should NOT see "ws://localhost:8000/ws" in browser console
# Should see request to /ws (relative URL)

# Check nginx config
docker compose exec frontend cat /etc/nginx/conf.d/default.conf
```

### API/Backend Issues

**"GROQ_API_KEY not set"**
```bash
# Make sure .env has the key
cat .env | grep GROQ_API_KEY

# Set it manually if missing
echo "GROQ_API_KEY=gsk_..." >> .env
docker compose restart backend
```

**"Permission denied creating project"**
```bash
# Check .env has correct PROJECTS_DIR
cat .env | grep PROJECTS_DIR

# Create the directory if it doesn't exist
mkdir -p /path/to/projects
chmod 755 /path/to/projects
```

**"Browser not found"**
```bash
# Check what browsers are available
which firefox
which chrome
which chromium

# Or set DEFAULT_BROWSER=default to use system default
echo "DEFAULT_BROWSER=default" >> .env
```

### Frontend Issues

**"WebSocket connection failed"**
```bash
# Frontend should auto-detect backend from nginx proxy
# Check browser console for exact URL/error

# If running locally (not Docker), ensure backend is running
curl http://localhost:8000/health   # Should return 200
```

**"Page blank or shows error"**
```bash
# Clear cache and rebuild frontend
docker compose down
docker compose build --no-cache
docker compose up
```

### Local Development Issues

**"ModuleNotFoundError: No module named 'backend'"**
```bash
# Set PYTHONPATH correctly before running backend
export PYTHONPATH=$(pwd)   # Linux/macOS
set PYTHONPATH=%cd%        # Windows

python backend/main.py
```

**"Port 8000 already in use"**
```bash
# Change PORT in .env
echo "PORT=8001" >> .env
python backend/main.py  # Will use 8001
```

**"PyAudio build errors"**
```bash
# PyAudio can be tricky to install; try using conda instead
conda install pyaudio

# Or skip voice features
# pip install -r requirements.txt   # Don't install requirements-voice.txt
```

### Check Logs

```bash
# Local development
tail -f logs/jarvis.log

# Docker
docker compose logs -f              # All services
docker compose logs -f backend      # Just backend
docker compose logs -f frontend     # Just frontend

# Follow new logs only
docker compose logs --follow --timestamps
```

---

## Performance Tips

### Docker
```bash
# Limit resource usage
# Edit docker-compose.yml and set:
deploy:
  resources:
    limits:
      memory: 1g
      cpus: "2.0"

# Enable BuildKit for faster builds
export DOCKER_BUILDKIT=1
docker compose build --no-cache
```

### Local Development
```bash
# Use development mode (faster with hot reload)
cd frontend
npm run dev              # Vite dev server with HMR

# Backend auto-reload (with watchdog)
pip install watchdog
python -m watchdog.auto_reload backend/main.py
```

---

## Production Deployment

For production beyond Docker Compose:

1. **Use managed database** (PostgreSQL instead of SQLite)
2. **Enable HTTPS** (Let's Encrypt + nginx)
3. **Use secrets manager** (HashiCorp Vault, AWS Secrets Manager)
4. **Add reverse proxy** (load balancer, API gateway)
5. **Monitor logs** (ELK stack, Datadog, etc.)
6. **Enable CORS properly** (specify frontend URL instead of `*`)
7. **Rate limiting** (nginx `limit_req`, Redis backend)

See `docs/PRODUCTION_CHECKLIST.md` and `docs/DEPLOYMENT.md` for details.

---

## Getting Help

- **Documentation**: See `docs/` folder
- **Issues**: Open an issue on GitHub
- **Logs**: Always check `docker compose logs` or `logs/jarvis.log` first
- **Groq API**: https://console.groq.com/playground
- **Docker Docs**: https://docs.docker.com

---

## Quick Reference Commands

```bash
# Docker
docker compose up                      # Start all
docker compose up -d                   # Background
docker compose down                    # Stop all
docker compose logs -f                 # View logs
docker compose ps                      # Status
docker compose restart backend         # Restart service

# Local
export PYTHONPATH=$(pwd)               # Set Python path
python backend/main.py                 # Start backend
npm run dev                            # Start frontend (from frontend/)

# Utilities
curl http://localhost:8000/health      # Check backend health
docker exec jarvis-backend curl http://localhost:8000/  # From container
```

---

**Happy Jarvis-ing!** 🤖
