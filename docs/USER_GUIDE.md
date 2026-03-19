# Jarvis Assistant - User Guide

Complete guide to using Jarvis, your AI-powered personal assistant.

## Table of Contents

- [Getting Started](#getting-started)
- [Interface Overview](#interface-overview)
- [Features](#features)
- [Voice Commands](#voice-commands)
- [Tips and Tricks](#tips-and-tricks)
- [FAQ](#faq)

## Getting Started

### First Launch

1. **Open Jarvis** - Navigate to `http://localhost:3000`
2. **Check Connection** - Green indicator means backend is connected
3. **Try a Command** - Type "Hello" or click a suggestion card

### Interface Tour

The interface has three main views accessible from the sidebar:

1. **Chat** - Main interaction area
2. **Calendar** - Manage tasks and events
3. **Settings** - Configure voice and system settings

## Interface Overview

### Chat View

The primary interface for interacting with Jarvis.

**Components:**
- **Message Input** - Bottom bar for typing commands
- **Send Button** - Click or press Enter to send
- **Message History** - Scrollable conversation log
- **Suggestion Cards** - Quick action buttons (shown when empty)

**Features:**
- Real-time responses
- Command history
- Error messages in red
- Timestamps on all messages

### Calendar View

Manage your schedule and tasks.

**Actions:**
- **Add Event** - Click "+Add Event" button
- **View Events** - See upcoming schedule
- **Delete Event** - Click trash icon
- **Quick Actions** - Today/Tomorrow/Week filters

### Settings View

Configure Jarvis and check system status.

**Sections:**
- **System Status** - Check service availability
- **Speaker Recognition** - Enroll voice profiles
- **Voice Settings** - Adjust TTS volume and speed
- **Data Management** - Clear history

## Features

### 1. Browser Automation

Open websites and perform searches directly from Jarvis.

**Commands:**
```
"Open YouTube"
"Open GitHub"
"Search for Python tutorials"
"Go to reddit"
"Browse amazon"
```

**Supported Sites:**
- YouTube, GitHub, Gmail, Google
- Twitter/X, LinkedIn, Reddit
- Amazon, Netflix, Facebook
- StackOverflow, and more!

**Custom URLs:**
```
"Open example.com"
"Go to my-site.io"
```

### 2. Calendar & Task Management

Keep track of your schedule and to-dos.

**Add Events:**
```
"Add meeting tomorrow at 5 PM"
"Create task: Buy groceries"
"Schedule dentist appointment next Monday at 2"
```

**View Events:**
```
"What tasks do I have today?"
"Show my calendar"
"What's on my schedule tomorrow?"
"List this week's events"
```

**Delete Events:**
```
"Delete my dentist appointment"
"Remove the meeting"
"Cancel tomorrow's task"
```

### 3. VS Code Integration

Quickly access your projects.

**Commands:**
```
"Open VS Code"
"Show my projects"
"List all projects"
"Open the Jarvis project"
"Open my website project in VS Code"
```

**Project Detection:**
Jarvis automatically scans common project directories:
- `~/projects/`
- `~/workspace/`
- `~/dev/`
- `~/code/`
- `~/Documents/projects/`

### 4. Gmail Automation

Manage your email hands-free.

**Check Email:**
```
"Do I have any new emails?"
"Check my inbox"
"Show recent emails"
"Read my latest email"
```

**Send Email:**
```
"Send email to john@example.com saying I'll be late"
"Email Alex about the meeting"
```

**Recommended send format (best for voice):**
```
"Send email to alex@example.com subject Project Update saying We completed the first module."
```

**Note:** Sending email now uses SMTP configuration.

### SMTP Setup (Required For Send Email)

1. Use an SMTP provider (Gmail SMTP, Outlook SMTP, Zoho SMTP, etc.).
2. Add these values in .env:
   - SMTP_ENABLED=true
   - SMTP_HOST=smtp.gmail.com
   - SMTP_PORT=587
   - SMTP_USERNAME=your_email@gmail.com
   - SMTP_PASSWORD=your_app_password
   - SMTP_FROM_EMAIL=your_email@gmail.com
   - SMTP_USE_TLS=true
   - SMTP_USE_SSL=false
3. Restart backend.

For Gmail SMTP, create an App Password from Google Account security (requires 2-step verification).

### 5. File System Search

Find files quickly across your system.

**Commands:**
```
"Find my resume PDF"
"Search for Python files"
"Locate project report"
"Find document about taxes"
```

**Search Locations:**
- `~/Documents/`
- `~/Downloads/`
- Custom paths (configure in settings)

**Open Files:**
```
"Open resume.pdf"
"Open my notes"
```

### 6. System Utilities

Get system information and control.

**Time & Date:**
```
"What time is it?"
"What's the date?"
"Tell me the time"
```

**Battery:**
```
"Check battery"
"How much battery left?"
"Battery percentage"
```

**System Stats:**
```
"Show CPU usage"
"Check RAM"
"System stats"
"Memory usage"
```

**Screenshots:**
```
"Take a screenshot"
"Capture screen"
```

**Volume Control:**
```
"Set volume to 50"
"Increase volume"
"Decrease volume"
```

## Voice Commands

### Enabling Voice

1. Click the **microphone icon** in the sidebar
2. Allow browser microphone permissions
3. Speak your command clearly
4. Jarvis will process and respond with voice

### Voice Tips

- **Speak clearly** at normal pace
- **Use keywords** from command examples
- **Wait for processing** (you'll see a thinking indicator)
- **Check ambient noise** for better recognition

### Speaker Recognition

Identify yourself by voice for personalized responses.

**Setup:**
1. Go to Settings
2. Enter your name
3. Click "Enroll"
4. Speak for 5 seconds when prompted

**Usage:**
- Click "Identify Current Speaker"
- Jarvis will recognize your voice profile

## Tips and Tricks

### Best Practices

1. **Be Specific** - "Open YouTube" is better than "Open video site"
2. **Use Natural Language** - Jarvis understands conversational commands
3. **Check Suggestions** - Click suggestion cards to see command examples
4. **Bookmark Favorites** - Save frequently used projects/sites

### Keyboard Shortcuts

- **Enter** - Send message
- **Esc** - Clear input (when focused)

### Command Patterns

Most commands follow these patterns:

- **Action + Target**: "Open GitHub", "Check battery"
- **Question Format**: "What time is it?", "Do I have emails?"
- **Create/Add**: "Add meeting", "Create task"
- **Delete/Remove**: "Delete task", "Cancel appointment"

### Productivity Tips

1. **Morning Routine**:
   ```
   "What's the time?"
   "Check battery"
   "What tasks do I have today?"
   "Do I have new emails?"
   ```

2. **Quick Breaks**:
   ```
   "Open YouTube"
   "Open Reddit"
   ```

3. **Work Session**:
   ```
   "Show my projects"
   "Open [project] in VS Code"
   "Search for documentation"
   ```

## FAQ

### General

**Q: Does Jarvis work offline?**
A: No, Jarvis requires internet connection for Groq AI processing.

**Q: Is my data stored in the cloud?**
A: No, all data is stored locally. Only queries go to Groq AI.

**Q: Can I use multiple devices?**
A: Yes, access Jarvis from any browser on your network.

### Features

**Q: Why isn't email sending working?**
A: Verify SMTP settings in .env and ensure your SMTP host/port are reachable from your network.

**Q: Can I add more websites?**
A: Yes, Jarvis understands most website names or you can use full URLs.

**Q: Where are screenshots saved?**
A: `~/Pictures/Jarvis_Screenshots/`

**Q: How do I change the browser?**
A: Edit `DEFAULT_BROWSER` in `.env` file.

### Voice

**Q: Voice not working?**
A: Check browser permissions and microphone settings.

**Q: Can I change the wake word?**
A: Edit `WAKE_WORD` in `.env` file.

**Q: Is speaker recognition required?**
A: No, it's optional. Disable in settings if not needed.

### Troubleshooting

**Q: Backend won't start?**
A: Check Groq API key is set in `.env` file.

**Q: Frontend shows "Connection Failed"?**
A: Ensure backend is running on port 8000.

**Q: Commands not working?**
A: Check logs at `logs/jarvis.log` for errors.

For more help, see [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)

## Advanced Usage

### Custom Search Paths

Edit `.env`:
```bash
SEARCH_PATHS=/home/user/Documents,/home/user/Projects,/mnt/data
```

### Custom Project Directories

```bash
PROJECTS_DIR=/home/user/workspace
```

### Groq Model Selection

Choose different models for speed vs quality:
```bash
GROQ_MODEL=llama-3.1-8b-instant  # Faster
GROQ_MODEL=llama-3.3-70b-versatile  # Better quality
```

## Getting Help

- **Documentation**: README.md, DEPLOYMENT.md
- **Issues**: Report bugs on GitHub
- **Logs**: Check `logs/jarvis.log` for debugging

---

**Happy Jarvis-ing! 🤖**
