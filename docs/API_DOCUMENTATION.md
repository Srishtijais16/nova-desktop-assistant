# Jarvis Assistant - API Documentation

Complete API reference for developers integrating with or extending Jarvis.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently no authentication required. For production, implement API keys or JWT tokens.

## REST Endpoints

### Health Check

Check system health and service status.

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "healthy",
  "services": {
    "browser": true,
    "calendar": true,
    "vscode": true,
    "gmail": false,
    "file_system": true,
    "system": true,
    "speech_to_text": true,
    "text_to_speech": true,
    "speaker_recognition": false
  }
}
```

### Root Endpoint

Get API information.

**Endpoint:** `GET /`

**Response:**
```json
{
  "name": "Jarvis Assistant API",
  "version": "1.0.0",
  "status": "online"
}
```

## WebSocket API

### Connection

**Endpoint:** `ws://localhost:8000/ws`

**Protocol:** WebSocket

### Message Format

All messages follow this structure:

```json
{
  "type": "message_type",
  "payload": {
    // message-specific data
  }
}
```

### Client → Server Messages

#### 1. Text Query

Send a text query to Jarvis.

```json
{
  "type": "query",
  "payload": {
    "query": "Open YouTube",
    "user_id": "user123",
    "speak": false
  }
}
```

**Payload:**
- `query` (required): The command or question
- `user_id` (optional): User identifier
- `speak` (optional): Enable voice response

#### 2. Voice Query

Trigger voice listening mode.

```json
{
  "type": "voice_query",
  "payload": {
    "user_id": "user123"
  }
}
```

#### 3. Start Listening

Activate continuous voice listening.

```json
{
  "type": "start_listening",
  "payload": {}
}
```

#### 4. Stop Listening

Deactivate voice listening.

```json
{
  "type": "stop_listening",
  "payload": {}
}
```

#### 5. Enroll Speaker

Register a new voice profile.

```json
{
  "type": "enroll_speaker",
  "payload": {
    "name": "John Doe"
  }
}
```

#### 6. Identify Speaker

Identify current speaker.

```json
{
  "type": "identify_speaker",
  "payload": {}
}
```

#### 7. List Speakers

Get all enrolled speakers.

```json
{
  "type": "list_speakers",
  "payload": {}
}
```

#### 8. Clear History

Clear conversation history.

```json
{
  "type": "clear_history",
  "payload": {
    "user_id": "user123"
  }
}
```

#### 9. Send Email (Direct)

Send email directly without relying on natural-language parsing.

```json
{
  "type": "send_email",
  "payload": {
    "recipient": "alex@example.com",
    "subject": "Project Update",
    "message": "We completed milestone one.",
    "user_id": "user123",
    "speak": false
  }
}
```

#### 10. Gmail Status

Get Gmail setup/authentication status for UI diagnostics.

```json
{
  "type": "gmail_status",
  "payload": {}
}
```

### Server → Client Messages

#### 1. Response

Query response from Jarvis.

```json
{
  "type": "response",
  "payload": {
    "success": true,
    "response": "Opening YouTube in your browser",
    "intent": "browser",
    "action": "open_website",
    "data": {
      "success": true,
      "url": "https://www.youtube.com"
    },
    "user_id": "user123"
  }
}
```

#### 2. Processing

Query is being processed.

```json
{
  "type": "processing",
  "payload": {
    "message": "Processing your request..."
  }
}
```

#### 3. Error

Error occurred.

```json
{
  "type": "error",
  "payload": {
    "message": "Could not connect to service"
  }
}
```

#### 4. Listening Status

Voice listening state changed.

```json
{
  "type": "listening_started",
  "payload": {
    "message": "Voice listening activated"
  }
}
```

```json
{
  "type": "listening_stopped",
  "payload": {
    "message": "Voice listening deactivated"
  }
}
```

#### 5. Speaker Enrollment

Speaker enrollment result.

```json
{
  "type": "enrollment_complete",
  "payload": {
    "success": true,
    "speaker": "John Doe"
  }
}
```

#### 6. Speaker Identification

Speaker identification result.

```json
{
  "type": "speaker_identified",
  "payload": {
    "speaker": "John Doe",
    "success": true
  }
}
```

#### 7. Speakers List

List of enrolled speakers.

```json
{
  "type": "speakers_list",
  "payload": {
    "speakers": ["John Doe", "Jane Smith"],
    "count": 2
  }
}
```

#### 8. History Cleared

Confirmation of history clear.

```json
{
  "type": "history_cleared",
  "payload": {
    "user_id": "user123"
  }
}
```

#### 9. Gmail Status

```json
{
  "type": "gmail_status",
  "payload": {
    "available": true,
    "authenticated": false,
    "credentials_path": "config/gmail_credentials.json",
    "token_path": "config/gmail_token.json",
    "credentials_file_exists": true,
    "token_file_exists": false
  }
}
```

## Intent System

Jarvis uses intent classification to route commands.

### Intent Types

- `browser` - Web browsing and searches
- `calendar` - Task and event management
- `vscode` - VS Code operations
- `gmail` - Email operations
- `file_system` - File search and operations
- `system` - System utilities
- `general` - General conversation

### Actions by Intent

#### Browser Actions
- `open_website`
- `search_web`

#### Calendar Actions
- `add_event`
- `list_events`
- `delete_event`

#### VS Code Actions
- `open_vscode`
- `list_projects`
- `open_project`

#### Gmail Actions
- `check_email`
- `check_new_email`
- `read_latest_email`
- `send_email`

#### File System Actions
- `find_file`
- `open_file`

#### System Actions
- `get_time`
- `get_battery`
- `get_system_stats`
- `take_screenshot`
- `set_volume`
- `adjust_volume`

## Service Response Formats

### Browser Service

```json
{
  "success": true,
  "message": "Opened https://www.youtube.com",
  "url": "https://www.youtube.com"
}
```

### Calendar Service

**Add Event:**
```json
{
  "success": true,
  "message": "Added event: Team Meeting",
  "event": {
    "id": 1,
    "title": "Team Meeting",
    "start_time": "2026-01-31T17:00:00"
  }
}
```

**List Events:**
```json
{
  "success": true,
  "message": "Found 3 events",
  "events": [
    {
      "id": 1,
      "title": "Team Meeting",
      "start_time": "2026-01-31T17:00:00",
      "status": "active"
    }
  ],
  "count": 3
}
```

### VS Code Service

```json
{
  "success": true,
  "message": "Found 5 projects",
  "projects": [
    {
      "name": "jarvis",
      "path": "/home/user/projects/jarvis",
      "type": "Python"
    }
  ],
  "count": 5
}
```

### Gmail Service

```json
{
  "success": true,
  "message": "You have 2 unread emails",
  "emails": [
    {
      "id": "abc123",
      "subject": "Meeting Tomorrow",
      "from": "john@example.com",
      "date": "2026-01-30",
      "snippet": "Just a reminder..."
    }
  ],
  "count": 2
}
```

### File Service

```json
{
  "success": true,
  "message": "Found 3 files matching 'resume'",
  "files": [
    {
      "name": "resume.pdf",
      "path": "/home/user/Documents/resume.pdf",
      "size": 245760,
      "modified": 1706644800.0
    }
  ],
  "count": 3
}
```

### System Service

```json
{
  "success": true,
  "message": "CPU: 25.3%, RAM: 45.2% (7.23/16.00 GB)",
  "data": {
    "cpu_percent": 25.3,
    "memory_percent": 45.2,
    "memory_used_gb": 7.23,
    "memory_total_gb": 16.0,
    "disk_percent": 62.1
  }
}
```

## Error Handling

### Error Response Format

```json
{
  "success": false,
  "response": "Error message",
  "intent": "error",
  "action": "error",
  "data": {
    "error": "Detailed error information"
  }
}
```

### Common Error Codes

- `400` - Bad Request (invalid parameters)
- `401` - Unauthorized (authentication required)
- `404` - Not Found (resource doesn't exist)
- `500` - Internal Server Error
- `503` - Service Unavailable

## Rate Limiting

Currently no rate limiting. For production, implement:

- 100 requests per minute per IP
- 1000 requests per hour per user
- WebSocket message throttling

## SDK Examples

### Python Client

```python
import websocket
import json

def on_message(ws, message):
    data = json.loads(message)
    print(f"Response: {data}")

def on_open(ws):
    # Send query
    ws.send(json.dumps({
        "type": "query",
        "payload": {
            "query": "Open YouTube",
            "user_id": "user123"
        }
    }))

ws = websocket.WebSocketApp(
    "ws://localhost:8000/ws",
    on_message=on_message,
    on_open=on_open
)

ws.run_forever()
```

### JavaScript Client

```javascript
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onopen = () => {
  ws.send(JSON.stringify({
    type: 'query',
    payload: {
      query: 'Open YouTube',
      user_id: 'user123'
    }
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Response:', data);
};
```

## Extending Jarvis

### Adding a New Service

1. Create service file: `backend/services/my_service.py`
2. Implement service class with `execute()` method
3. Register in `backend/main.py`
4. Add intent patterns to `intent_router.py`

### Adding New Intents

```python
# In intent_router.py
IntentType.MY_INTENT: [
    (r"pattern here", "action_name", 0.9),
]
```

## Best Practices

1. **Use WebSockets** for real-time interaction
2. **Handle errors** gracefully on client side
3. **Validate input** before sending
4. **Check health endpoint** before operations
5. **Implement reconnection** logic for WebSocket
6. **Log all requests** for debugging

## Support

- Issues: GitHub Issues
- Documentation: README.md, USER_GUIDE.md
- Email: support@example.com
