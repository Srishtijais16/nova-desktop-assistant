# Jarvis - AI-Powered Personal Assistant

A **production-ready** local AI-powered personal laptop assistant with voice and text interaction, built with Python (FastAPI + Groq AI) and React.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.10+-green)
![React](https://img.shields.io/badge/react-18.2+-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Docker](https://img.shields.io/badge/docker-ready-blue)

## 📚 Documentation

- **[User Guide](./docs/USER_GUIDE.md)** - Complete guide for using Jarvis
- **[Deployment Guide](./docs/DEPLOYMENT.md)** - Production deployment instructions
- **[API Documentation](./docs/API_DOCUMENTATION.md)** - API reference for developers
- **[Troubleshooting](./docs/TROUBLESHOOTING.md)** - Common issues and solutions
- **[Production Checklist](./docs/PRODUCTION_CHECKLIST.md)** - Pre-deployment checklist
- **[Project Structure](./docs/PROJECT_STRUCTURE.md)** - Complete project layout
- **[Production Enhancements](./docs/PRODUCTION_ENHANCEMENTS.md)** - What's been added

## Features

### Core Capabilities

- **Browser Automation** - Open websites and perform web searches (Firefox/Chrome)
- **Calendar & Task Management** - Manage events and tasks locally
- **VS Code Integration** - Detect and open projects in VS Code
- **Email Automation** - Send emails via SMTP and optionally read inbox via Gmail API
- **File System Search** - Find and open files across your system
- **System Utilities** - Check time, battery, CPU/RAM usage, take screenshots, control volume

### Interaction Modes

- **Text Input** - Type commands via the web interface
- **Voice Input** - Speech-to-text for hands-free control
- **Voice Output** - Text-to-speech responses
- **Speaker Recognition** - Identify users by voice for personalization

### Architecture

- **Modular Backend** - Python services with clear separation of concerns
- **Real-time Communication** - WebSocket for instant updates
- **Modern Frontend** - React with Tailwind CSS
- **AI-Powered** - Groq API for natural language understanding

## Prerequisites

- **Conda** (Miniconda or Anaconda)
- **Node.js** 16+ and npm
- **Python** 3.10+
- **Groq API Key** - Get from [https://console.groq.com/keys](https://console.groq.com/keys)

### Optional

- **SMTP Credentials** - For sending emails
- **Firefox** or **Chrome** browser
- **PortAudio** - For voice features (speech-to-text/text-to-speech)
  - Ubuntu/Debian: `sudo apt-get install portaudio19-dev python3-pyaudio`
  - Arch: `sudo pacman -S portaudio`
  - Fedora: `sudo dnf install portaudio-devel`

## Quick Start

### 🐳 Docker Quick Start (Recommended for Production)

```bash
# 1. Clone and navigate
cd jarvis

# 2. Configure environment
cp .env.production .env
nano .env  # Add your Groq API key

# 3. Start with Docker Compose
docker-compose up -d

# 4. Check status
docker-compose ps
docker-compose logs -f

# 5. Access Jarvis
# Open browser to http://localhost:3000
```

See [DEPLOYMENT.md](./docs/DEPLOYMENT.md) for detailed Docker deployment instructions.

### 💻 Local Development Setup

### 1. Clone & Navigate

```bash
cd jarvis
```

### 2. Run Setup Script

```bash
./scripts/setup_env.sh
```

This will:
- Create/activate the `jarvis` conda environment
- Install Python dependencies
- Install frontend dependencies
- Create necessary directories
- Generate `.env` file from template

### 3. Configure Environment

Edit `.env` file and add your Groq API key:

```bash
GROQ_API_KEY=your_groq_api_key_here
```

### 4. Run Jarvis

```bash
./scripts/run.sh
```

This starts both backend and frontend servers.

### 5. Open Browser

Navigate to [http://localhost:3000](http://localhost:3000)

## Manual Setup

### Backend Setup

```bash
# Activate conda environment
conda activate jarvis

# Install dependencies
cd backend
pip install -r requirements.txt

# Create .env file
cd ..
cp .env.example .env
# Edit .env and add your Groq API key

# Run backend (from jarvis directory)
export PYTHONPATH=$(pwd)
$env:PYTHONPATH = (Get-Location) #powershell command
cd backend
python main.py
```

Backend runs on `http://localhost:8000`

### Frontend Setup

```bash
# Install dependencies
cd frontend
npm install

# Run frontend
npm run dev
```

Frontend runs on `http://localhost:3000`

### Optional: Voice Features

To enable voice features (speech-to-text, text-to-speech, speaker recognition):

```bash
# 1. Install system dependencies first
# Ubuntu/Debian
sudo apt-get install portaudio19-dev python3-pyaudio

# 2. Activate conda environment
conda activate jarvis

# 3. Install voice dependencies
cd backend
pip install -r requirements-voice.txt
```

The system will work without voice features - you can still use text-based interaction.

## Project Structure

```
jarvis/
├── backend/
│   ├── main.py                 # FastAPI server with WebSocket
│   ├── config/
│   │   └── settings.py        # Configuration management
│   ├── core/
│   │   ├── assistant.py       # Main Jarvis assistant
│   │   └── intent_router.py  # Intent classification
│   ├── services/
│   │   ├── browser_service.py
│   │   ├── calendar_service.py
│   │   ├── vscode_service.py
│   │   ├── gmail_service.py
│   │   ├── file_service.py
│   │   └── system_service.py
│   ├── speech/
│   │   ├── speech_to_text.py
│   │   ├── text_to_speech.py
│   │   └── speaker_recognition.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── components/
│   │   │   ├── ChatView.jsx
│   │   │   ├── CalendarView.jsx
│   │   │   └── SettingsView.jsx
│   │   └── services/
│   │       └── websocket.js
│   └── package.json
├── scripts/
│   ├── setup_env.sh
│   └── run.sh
├── .env.example
└── README.md
```

## Usage Examples

### Browser Automation

```
"Open YouTube"
"Search for Python tutorials"
"Open GitHub"
```

### Calendar Management

```
"Add a meeting tomorrow at 5 PM"
"What tasks do I have today?"
"Delete my dentist appointment"
```

### VS Code

```
"Open VS Code"
"Show my projects"
"Open the Jarvis project in VS Code"
```

### Gmail

```
"Do I have any new emails?"
"Send an email to Alex saying I'll call later"
"Read my latest email"
```

### File System

```
"Find my resume PDF"
"Search for Python files in documents"
"Open project report"
```

### System Utilities

```
"What's the time?"
"Check battery"
"Show CPU usage"
"Take a screenshot"
```

## Configuration

### Environment Variables (.env)

```bash
# Groq AI
GROQ_API_KEY=your_key_here

# Server
HOST=localhost
PORT=8000
FRONTEND_PORT=3000

# Browser
DEFAULT_BROWSER=firefox

# VS Code
VSCODE_PATH=/usr/bin/code
PROJECTS_DIR=/home/user/projects

# Email Sending via SMTP (Required for send email)
SMTP_ENABLED=true
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
SMTP_FROM_EMAIL=your_email@gmail.com
SMTP_USE_TLS=true
SMTP_USE_SSL=false

# Gmail API (Optional, for inbox read/check)
GMAIL_CREDENTIALS_PATH=./config/gmail_credentials.json

# Speech
SPEECH_RECOGNITION_ENGINE=google
TTS_ENGINE=pyttsx3
ENABLE_SPEAKER_RECOGNITION=true
```

### SMTP Setup For Send Email (Recommended)

1. Choose an SMTP provider (Gmail SMTP, Outlook SMTP, etc.)
2. Fill SMTP_* variables in `.env`
3. Restart backend

For Gmail SMTP:
1. Enable 2-Step Verification on Google account
2. Create an App Password
3. Use that app password as `SMTP_PASSWORD`

### Gmail API Setup (Optional, inbox read/check only)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable Gmail API
4. Create OAuth 2.0 credentials
5. Download credentials JSON
6. Save as `backend/config/gmail_credentials.json`
7. Run Jarvis - it will prompt for OAuth authorization on first use

## API Documentation

### WebSocket Messages

#### Send Query
```json
{
  "type": "query",
  "payload": {
    "query": "What's the weather?",
    "user_id": "user123",
    "speak": false
  }
}
```

#### Response
```json
{
  "type": "response",
  "payload": {
    "success": true,
    "response": "Here's the weather...",
    "intent": "general",
    "action": "chat"
  }
}
```

### REST Endpoints

- `GET /` - API info
- `GET /health` - Health check and service status

## Development

### Running in Development Mode

```bash
# Backend with auto-reload (from jarvis directory)
export PYTHONPATH=$(pwd)
cd backend
uvicorn main:app --reload --port 8000

# Frontend with hot reload (in another terminal)
cd frontend
npm run dev
```

### Building for Production

```bash
# Frontend
cd frontend
npm run build
```

## Troubleshooting

### Backend won't start

- Check if port 8000 is available
- Verify conda environment is activated
- Check Groq API key in `.env`

### Frontend won't connect

- Ensure backend is running on port 8000
- Check browser console for errors
- Verify WebSocket connection

### Speech recognition not working

- Install PyAudio: `conda install pyaudio`
- Check microphone permissions
- Test microphone with other apps

### Gmail not working

- Verify credentials file exists
- Check OAuth token hasn't expired
- Re-authenticate if needed

## Tech Stack

### Backend
- **Python 3.10+**
- **FastAPI** - Web framework
- **Groq** - AI inference
- **WebSockets** - Real-time communication
- **SpeechRecognition** - STT
- **pyttsx3** - TTS
- **Resemblyzer** - Speaker recognition
- **Selenium** - Browser automation
- **Gmail API** - Email integration

### Frontend
- **React 18**
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **React Router** - Navigation
- **Lucide React** - Icons

## Future Enhancements

- [ ] Wake word detection
- [ ] Multi-language support
- [ ] Custom voice commands
- [ ] Integration with more services (Spotify, Slack, etc.)
- [ ] Mobile app
- [ ] Docker deployment
- [ ] Cloud sync for calendar/tasks

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

MIT License - See LICENSE file for details

## Acknowledgments

- Groq for providing the AI inference API
- Anthropic for Claude AI assistance in development
- Open source community for the amazing libraries

## Support

For issues or questions:
- Create an issue on GitHub
- Check existing documentation
- Review troubleshooting section

---

Built with by the Jarvis Team
