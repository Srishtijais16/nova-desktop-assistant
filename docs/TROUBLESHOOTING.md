# Jarvis Assistant - Troubleshooting Guide

Common issues and their solutions.

## Installation Issues

### PyAudio Won't Install

**Symptoms:**
```
error: command '/usr/bin/gcc' failed with exit code 1
fatal error: portaudio.h: No such file or directory
```

**Solution:**
```bash
# Ubuntu/Debian
sudo apt-get install portaudio19-dev python3-pyaudio

# Then retry
pip install pyaudio
```

**Alternative:** Skip voice features during setup when prompted.

### Conda Environment Not Found

**Symptoms:**
```
conda: command not found
```

**Solution:**
```bash
# Add conda to PATH
export PATH="$HOME/miniconda3/bin:$PATH"

# Or reinstall Miniconda
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh
```

### npm Install Fails

**Symptoms:**
```
npm ERR! code EACCES
npm ERR! syscall access
```

**Solution:**
```bash
# Fix permissions
sudo chown -R $USER ~/.npm
sudo chown -R $USER /usr/local/lib/node_modules

# Or use nvm
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
nvm install 18
```

## Runtime Issues

### Backend Won't Start

#### Issue 1: Module Not Found

**Symptoms:**
```
ModuleNotFoundError: No module named 'backend'
```

**Solution:**
```bash
# Set PYTHONPATH
export PYTHONPATH=$(pwd)
cd backend
python main.py
```

Or use the run script:
```bash
./scripts/run.sh
```

#### Issue 2: Groq API Key Missing

**Symptoms:**
```
error parsing value for field "groq_api_key"
GROQ_API_KEY is not set
```

**Solution:**
1. Create `.env` file: `cp .env.example .env`
2. Add your key: `GROQ_API_KEY=gsk_...`
3. Restart backend

#### Issue 3: Port Already in Use

**Symptoms:**
```
OSError: [Errno 98] Address already in use
```

**Solution:**
```bash
# Find process using port 8000
lsof -i :8000

# Kill it
kill -9 <PID>

# Or use different port
PORT=8001 python backend/main.py
```

### Frontend Won't Start

#### Issue 1: Port 3000 In Use

**Solution:**
```bash
# Use different port
PORT=3001 npm run dev

# Or kill process on 3000
lsof -i :3000
kill -9 <PID>
```

#### Issue 2: Dependencies Not Installed

**Symptoms:**
```
Error: Cannot find module 'react'
```

**Solution:**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Connection Issues

#### Frontend Can't Connect to Backend

**Symptoms:**
- "Connection Failed" message
- Red status indicator
- Console errors: `WebSocket connection failed`

**Checklist:**
1. Is backend running? Check `http://localhost:8000/health`
2. Correct ports? Backend=8000, Frontend=3000
3. Firewall blocking? Allow ports 8000 and 3000
4. Browser console shows errors?

**Solution:**
```bash
# Verify backend is running
curl http://localhost:8000/health

# Check WebSocket
wscat -c ws://localhost:8000/ws

# Restart both services
./scripts/run.sh
```

## Feature-Specific Issues

### Browser Automation

#### Issue: Firefox Not Found

**Symptoms:**
```
selenium.common.exceptions.WebDriverException: Message: 'geckodriver' executable needs to be in PATH
```

**Solution:**
```bash
# Install Firefox
sudo apt-get install firefox

# Install geckodriver
wget https://github.com/mozilla/geckodriver/releases/download/v0.33.0/geckodriver-v0.33.0-linux64.tar.gz
tar -xzf geckodriver-v0.33.0-linux64.tar.gz
sudo mv geckodriver /usr/local/bin/
```

#### Issue: Chrome Not Working

**Solution:**
```bash
# Install Chrome
wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
sudo dpkg -i google-chrome-stable_current_amd64.deb

# Change browser in .env
DEFAULT_BROWSER=chrome
```

### Gmail

#### Issue: Gmail Not Authenticated

**Symptoms:**
```
Not authenticated with Gmail
```

**Solution:**
1. Get OAuth credentials from Google Cloud Console
2. Save as `backend/config/gmail_credentials.json`
3. Run Jarvis - it will open browser for OAuth
4. Grant permissions
5. Token saved automatically

#### Issue: Gmail Token Expired

**Symptoms:**
```
Token has been expired or revoked
```

**Solution:**
```bash
# Delete old token
rm backend/config/gmail_token.json

# Restart - will re-authenticate
```

### VS Code

#### Issue: VS Code Not Found

**Symptoms:**
```
VS Code (code) not found in PATH
```

**Solution:**
```bash
# Install VS Code
sudo snap install --classic code

# Or from .deb
wget -O code.deb 'https://code.visualstudio.com/sha/download?build=stable&os=linux-deb-x64'
sudo dpkg -i code.deb

# Verify
which code
```

#### Issue: No Projects Found

**Solution:**
1. Check `PROJECTS_DIR` in `.env`
2. Ensure projects have indicators (`.git`, `package.json`, etc.)
3. Add custom paths in settings

### File Search

#### Issue: Files Not Found

**Checklist:**
1. Are search paths correct? Check `.env` → `SEARCH_PATHS`
2. Do you have read permissions?
3. Is file name spelled correctly?

**Solution:**
```bash
# Test search paths
ls ~/Documents
ls ~/Downloads

# Add custom paths in .env
SEARCH_PATHS=/home/user/Documents,/home/user/Projects,/mnt/data
```

### Voice Features

#### Issue: Microphone Not Working

**Checklist:**
1. Browser permissions granted?
2. Correct microphone selected?
3. Microphone working in other apps?

**Solution:**
```bash
# Test microphone
arecord -d 5 test.wav
aplay test.wav

# Check PulseAudio
pactl list sources
```

#### Issue: TTS Not Working

**Symptoms:**
```
TTS not available
```

**Solution:**
```bash
# Install espeak
sudo apt-get install espeak

# Test
espeak "Hello World"
```

#### Issue: Speaker Recognition Fails

**Solution:**
1. Ensure resemblyzer installed: `pip install resemblyzer`
2. Record in quiet environment
3. Speak clearly for 5+ seconds
4. Try re-enrolling

## Docker Issues

### Build Fails

**Solution:**
```bash
# Clean docker cache
docker system prune -a

# Rebuild with no cache
docker-compose build --no-cache
```

### Container Won't Start

**Symptoms:**
```
Error: Container exited with code 1
```

**Solution:**
```bash
# Check logs
docker-compose logs backend

# Run interactively
docker run -it jarvis-backend /bin/bash

# Check environment variables
docker-compose config
```

### Permission Denied

**Symptoms:**
```
PermissionError: [Errno 13] Permission denied: '/app/data'
```

**Solution:**
```bash
# Fix volume permissions
sudo chown -R 1000:1000 data/ logs/ models/

# Or run with user
docker-compose run --user $(id -u):$(id -g) backend
```

## Performance Issues

### Slow Response Times

**Causes:**
- Slow internet connection
- Groq API rate limits
- Heavy system load

**Solutions:**
1. Check internet speed
2. Use faster model: `GROQ_MODEL=llama-3.1-8b-instant`
3. Close other applications
4. Increase system resources

### High Memory Usage

**Solution:**
```bash
# Check memory
free -h

# Restart services
docker-compose restart

# Limit container memory
docker run -m 512m jarvis-backend
```

## Logging and Debugging

### Enable Debug Logging

```bash
# In .env
LOG_LEVEL=DEBUG

# Restart services
```

### Check Logs

```bash
# Application logs
tail -f logs/jarvis.log

# Docker logs
docker-compose logs -f

# Systemd logs
journalctl -u jarvis-backend -f
```

### Debug WebSocket

```bash
# Install wscat
npm install -g wscat

# Connect to WebSocket
wscat -c ws://localhost:8000/ws

# Send test message
{"type": "query", "payload": {"query": "Hello"}}
```

## Getting Help

### Before Asking for Help

1. Check this troubleshooting guide
2. Review logs in `logs/jarvis.log`
3. Test with `curl http://localhost:8000/health`
4. Try in incognito/private browser window
5. Restart both backend and frontend

### Reporting Issues

Include:
- Error messages (full stack trace)
- Log excerpts
- System info (OS, Python version)
- Steps to reproduce
- Expected vs actual behavior

### Community Support

- GitHub Issues
- Documentation
- Stack Overflow (tag: jarvis-assistant)

## Quick Fixes

### Reset Everything

```bash
# Stop all services
docker-compose down

# Clean data (WARNING: Deletes everything!)
rm -rf data/* logs/* models/voice_models/*

# Rebuild and restart
docker-compose up --build -d
```

### Fresh Start

```bash
# Backup data
tar -czf jarvis-backup.tar.gz data/ config/

# Remove and reinstall
rm -rf backend/node_modules frontend/node_modules
./scripts/setup_env.sh
```

---

**Still having issues?** Create an issue on GitHub with detailed information.
