# Jarvis Assistant - Complete Project Structure

## Directory Tree

```
jarvis/
├── backend/                          # Python backend
│   ├── main.py                      # FastAPI server with WebSocket
│   ├── requirements.txt             # Core dependencies
│   ├── requirements-voice.txt       # Optional voice dependencies
│   │
│   ├── config/                      # Configuration
│   │   ├── __init__.py
│   │   └── settings.py             # Settings and environment
│   │
│   ├── core/                        # Core logic
│   │   ├── __init__.py
│   │   ├── assistant.py            # Main Jarvis AI assistant
│   │   └── intent_router.py        # Intent classification
│   │
│   ├── services/                    # Feature services
│   │   ├── __init__.py
│   │   ├── browser_service.py      # Web browsing
│   │   ├── calendar_service.py     # Calendar/tasks
│   │   ├── vscode_service.py       # VS Code integration
│   │   ├── gmail_service.py        # Email automation
│   │   ├── file_service.py         # File search
│   │   └── system_service.py       # System utilities
│   │
│   ├── speech/                      # Voice features
│   │   ├── __init__.py
│   │   ├── speech_to_text.py       # STT engine
│   │   ├── text_to_speech.py       # TTS engine
│   │   └── speaker_recognition.py  # Voice identification
│   │
│   └── utils/                       # Utilities
│       ├── __init__.py
│       ├── logger.py               # Logging configuration
│       ├── validators.py           # Input validation
│       └── startup_checks.py       # System validation
│
├── frontend/                         # React frontend
│   ├── public/                      # Static assets
│   ├── src/
│   │   ├── main.jsx                # Entry point
│   │   ├── App.jsx                 # Main app component
│   │   ├── index.css               # Global styles
│   │   │
│   │   ├── components/             # React components
│   │   │   ├── Sidebar.jsx         # Navigation sidebar
│   │   │   ├── ChatView.jsx        # Main chat interface
│   │   │   ├── CalendarView.jsx    # Calendar management
│   │   │   └── SettingsView.jsx    # Settings panel
│   │   │
│   │   └── services/               # Frontend services
│   │       └── websocket.js        # WebSocket client
│   │
│   ├── package.json                # Node dependencies
│   ├── vite.config.js              # Vite configuration
│   ├── tailwind.config.js          # Tailwind CSS config
│   └── postcss.config.js           # PostCSS config
│
├── data/                            # Application data
│   ├── calendar.db                 # Calendar database
│   ├── jarvis.db                   # Main database
│   └── file_index.db               # File search index
│
├── logs/                            # Application logs
│   └── jarvis.log                  # Main log file
│
├── models/                          # ML models
│   └── voice_models/               # Voice recognition models
│
├── config/                          # User configuration
│   ├── gmail_credentials.json      # Gmail OAuth (if configured)
│   └── gmail_token.json            # Gmail token (auto-generated)
│
├── scripts/                         # Utility scripts
│   ├── setup_env.sh                # Environment setup
│   └── run.sh                      # Run application
│
├── Dockerfile.backend               # Backend Docker image
├── Dockerfile.frontend              # Frontend Docker image
├── docker-compose.yml               # Docker orchestration
├── nginx.conf                       # Nginx configuration
├── .dockerignore                    # Docker build exclusions
│
├── .env.example                     # Environment template (dev)
├── .env.production                  # Environment template (prod)
├── .gitignore                       # Git exclusions
│
├── docs/                            # Documentation
│   ├── README.md                    # Documentation index
│   ├── DEPLOYMENT.md                # Deployment guide
│   ├── USER_GUIDE.md                # User manual
│   ├── API_DOCUMENTATION.md         # API reference
│   ├── TROUBLESHOOTING.md           # Problem solving
│   ├── PRODUCTION_CHECKLIST.md      # Deployment checklist
│   ├── PRODUCTION_ENHANCEMENTS.md   # Enhancement summary
│   └── PROJECT_STRUCTURE.md         # This file
│
└── README.md                        # Main entry point
```

## File Counts

**Backend:**
- Python files: 20+
- Services: 6
- Utilities: 3
- Configuration: 1

**Frontend:**
- React components: 4
- Services: 1
- Configuration: 4

**Documentation:**
- Total: 8 files
- Lines: 2500+

**Docker:**
- Dockerfiles: 2
- Compose files: 1
- Config files: 2

**Scripts:**
- Setup/deployment: 2

## Key Components

### Backend Services

| Service | Purpose | File |
|---------|---------|------|
| Browser | Web automation | `browser_service.py` |
| Calendar | Event/task management | `calendar_service.py` |
| VS Code | IDE integration | `vscode_service.py` |
| Gmail | Email automation | `gmail_service.py` |
| File | File search/open | `file_service.py` |
| System | System utilities | `system_service.py` |

### Frontend Views

| View | Purpose | File |
|------|---------|------|
| Chat | Main interaction | `ChatView.jsx` |
| Calendar | Task management | `CalendarView.jsx` |
| Settings | Configuration | `SettingsView.jsx` |
| Sidebar | Navigation | `Sidebar.jsx` |

### Documentation

| Document | Purpose | Lines |
|----------|---------|-------|
| README | Overview & quick start | 500+ |
| DEPLOYMENT | Production deployment | 420+ |
| USER_GUIDE | Complete user manual | 600+ |
| API_DOCUMENTATION | API reference | 450+ |
| TROUBLESHOOTING | Problem solving | 400+ |
| PRODUCTION_CHECKLIST | Pre-deploy checklist | 200+ |

## Dependencies

### Backend (Python)
- FastAPI - Web framework
- Groq - AI inference
- WebSockets - Real-time communication
- Selenium - Browser automation
- Gmail API - Email integration
- SQLAlchemy - Database ORM
- Loguru - Logging
- And 30+ more...

### Frontend (Node.js)
- React - UI framework
- Vite - Build tool
- Tailwind CSS - Styling
- React Router - Navigation
- Lucide React - Icons

## Data Storage

| Data | Location | Format |
|------|----------|--------|
| Calendar/Tasks | `data/calendar.db` | SQLite |
| Application data | `data/jarvis.db` | SQLite |
| File index | `data/file_index.db` | SQLite |
| Voice profiles | `models/voice_models/` | Pickle |
| Logs | `logs/jarvis.log` | Text |

## Configuration Files

| File | Purpose |
|------|---------|
| `.env` | Environment variables |
| `settings.py` | Application settings |
| `tailwind.config.js` | CSS framework |
| `vite.config.js` | Build configuration |
| `docker-compose.yml` | Container orchestration |
| `nginx.conf` | Web server config |

## Ports

| Service | Port | Purpose |
|---------|------|---------|
| Backend | 8000 | API & WebSocket |
| Frontend | 3000 | Web UI |
| Nginx | 80 | Production proxy |

## Environment Variables

See `.env.example` and `.env.production` for complete list.

**Essential:**
- `GROQ_API_KEY` - Required
- `HOST` - Server host
- `PORT` - Server port

**Optional:**
- `GMAIL_CREDENTIALS_PATH` - Email features
- `PROJECTS_DIR` - VS Code integration
- `SEARCH_PATHS` - File search locations
- `GROQ_MODEL` - AI model selection

## Development

### Start Development
```bash
# Backend
export PYTHONPATH=$(pwd)
cd backend && python main.py

# Frontend
cd frontend && npm run dev
```

### Production Build
```bash
# Docker
docker-compose up --build

# Or manual
npm run build
```

## Size Estimates

- **Backend code:** ~3,500 lines
- **Frontend code:** ~1,500 lines
- **Documentation:** ~2,500 lines
- **Configuration:** ~500 lines
- **Total:** ~8,000 lines

## Technologies

**Languages:**
- Python 3.10+
- JavaScript (ES6+)
- Bash

**Frameworks:**
- FastAPI (Python)
- React 18 (JavaScript)

**Databases:**
- SQLite (embedded)

**AI:**
- Groq API (Llama 3.3)

**Deployment:**
- Docker
- Docker Compose
- Nginx

## License

MIT License - See LICENSE file

---

**Last Updated:** 2026-01-30
**Version:** 1.0.0
**Status:** Production Ready ✅
