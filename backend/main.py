"""
Jarvis Assistant Backend Server
FastAPI with WebSocket support for real-time communication
"""
import asyncio
import sys
from pathlib import Path
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Set
import uvicorn

# Allow running as `python backend/main.py` by ensuring project root is importable.
if __package__ is None or __package__ == "":
    project_root = Path(__file__).resolve().parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

from backend.config.settings import settings
from backend.core.assistant import JarvisAssistant
from backend.core.intent_router import IntentType
from backend.services.browser_service import BrowserService
from backend.services.calendar_service import CalendarService
from backend.services.vscode_service import VSCodeService
from backend.services.gmail_service import GmailService
from backend.services.file_service import FileService
from backend.services.system_service import SystemService
from backend.speech.speech_to_text import SpeechToText
from backend.speech.text_to_speech import TextToSpeech
from backend.speech.speaker_recognition import SpeakerRecognition
from backend.utils.logger import log


# Initialize FastAPI app
app = FastAPI(
    title="Jarvis Assistant API",
    description="Local AI-powered personal assistant",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize assistant and services
assistant = JarvisAssistant()

# Initialize services
browser_service = BrowserService()
calendar_service = CalendarService()
vscode_service = VSCodeService()
gmail_service = GmailService()
file_service = FileService()
system_service = SystemService()

# Register services with assistant
assistant.register_service(IntentType.BROWSER, browser_service)
assistant.register_service(IntentType.CALENDAR, calendar_service)
assistant.register_service(IntentType.VSCODE, vscode_service)
assistant.register_service(IntentType.GMAIL, gmail_service)
assistant.register_service(IntentType.FILE_SYSTEM, file_service)
assistant.register_service(IntentType.SYSTEM, system_service)

# Initialize speech services
stt = SpeechToText()
tts = TextToSpeech()
speaker_recognition = SpeakerRecognition()

# WebSocket connection manager
class ConnectionManager:
    """Manage WebSocket connections"""

    def __init__(self):
        self.active_connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)
        log.info(f"Client connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.discard(websocket)
        log.info(f"Client disconnected. Total connections: {len(self.active_connections)}")

    async def send_message(self, websocket: WebSocket, message: dict):
        await websocket.send_json(message)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass


manager = ConnectionManager()
listening_tasks: Dict[WebSocket, asyncio.Task] = {}


@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    from backend.utils.startup_checks import run_startup_checks

    log.info("=" * 60)
    log.info("Jarvis Assistant Backend Starting...")
    log.info(f"Server: {settings.host}:{settings.port}")
    log.info(f"Groq Model: {settings.groq_model}")
    log.info("=" * 60)

    # Run startup validation checks
    run_startup_checks(strict=False)


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown"""
    log.info("Jarvis Assistant Backend Shutting Down...")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "Jarvis Assistant API",
        "version": "1.0.0",
        "status": "online"
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "services": {
            "browser": True,
            "calendar": True,
            "vscode": True,
            "gmail": gmail_service.authenticated if gmail_service else False,
            "file_system": True,
            "system": True,
            "speech_to_text": stt is not None,
            "text_to_speech": tts.enabled if tts else False,
            "speaker_recognition": speaker_recognition.enabled if speaker_recognition else False
        }
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time communication"""
    await manager.connect(websocket)

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_json()

            message_type = data.get('type')
            payload = data.get('payload', {})

            log.info(f"Received WebSocket message: {message_type}")

            # Handle different message types
            if message_type == 'query':
                await handle_query(websocket, payload)

            elif message_type == 'voice_query':
                await handle_voice_query(websocket, payload)

            elif message_type == 'start_listening':
                await handle_start_listening(websocket, payload)

            elif message_type == 'stop_listening':
                await handle_stop_listening(websocket)

            elif message_type == 'enroll_speaker':
                await handle_enroll_speaker(websocket, payload)

            elif message_type == 'identify_speaker':
                await handle_identify_speaker(websocket)

            elif message_type == 'list_speakers':
                await handle_list_speakers(websocket)

            elif message_type == 'send_email':
                await handle_send_email(websocket, payload)

            elif message_type == 'gmail_status':
                await handle_gmail_status(websocket)

            elif message_type == 'clear_history':
                user_id = payload.get('user_id')
                assistant.clear_history(user_id)
                await manager.send_message(websocket, {
                    'type': 'history_cleared',
                    'payload': {'user_id': user_id}
                })

            else:
                await manager.send_message(websocket, {
                    'type': 'error',
                    'payload': {'message': f'Unknown message type: {message_type}'}
                })

    except WebSocketDisconnect:
        task = listening_tasks.pop(websocket, None)
        if task and not task.done():
            task.cancel()
        manager.disconnect(websocket)
    except Exception as e:
        log.error(f"WebSocket error: {str(e)}")
        task = listening_tasks.pop(websocket, None)
        if task and not task.done():
            task.cancel()
        manager.disconnect(websocket)


async def handle_query(websocket: WebSocket, payload: Dict):
    """Handle text query"""
    query = payload.get('query', '')
    user_id = payload.get('user_id')

    # Send processing status
    await manager.send_message(websocket, {
        'type': 'processing',
        'payload': {'message': 'Processing your request...'}
    })

    # Process query
    result = await assistant.process_query(query, user_id=user_id)

    # Send response
    await manager.send_message(websocket, {
        'type': 'response',
        'payload': result
    })

    # Optionally speak response
    if tts and tts.enabled and payload.get('speak', False):
        speak_wait = payload.get('speak_wait', False)
        await asyncio.to_thread(tts.speak, result['response'], speak_wait)


async def handle_voice_query(websocket: WebSocket, payload: Dict):
    """Handle voice query"""
    # This would be for receiving audio data from client
    # For simplicity, we'll use local microphone
    await manager.send_message(websocket, {
        'type': 'listening',
        'payload': {'message': 'Listening...'}
    })

    timeout = int(payload.get('timeout', 5))
    phrase_time_limit = int(payload.get('phrase_time_limit', 10))

    # Keep total speech processing bounded to avoid long hangs.
    max_total = timeout + phrase_time_limit + 12
    try:
        text = await asyncio.wait_for(
            asyncio.to_thread(stt.listen, timeout, phrase_time_limit),
            timeout=max_total
        )
    except asyncio.TimeoutError:
        await manager.send_message(websocket, {
            'type': 'error',
            'payload': {'message': 'Speech recognition timed out. Please try again.'}
        })
        return
    except asyncio.CancelledError:
        log.info("Voice listening task cancelled")
        return

    if text:
        await manager.send_message(websocket, {
            'type': 'voice_transcript',
            'payload': {'text': text}
        })

        # Process as regular query
        await handle_query(websocket, {
            'query': text,
            'user_id': payload.get('user_id'),
            'speak': True,
            'speak_wait': True
        })
    else:
        await manager.send_message(websocket, {
            'type': 'error',
            'payload': {'message': 'Could not understand speech'}
        })


async def handle_start_listening(websocket: WebSocket, payload: Dict):
    """Start voice listening mode"""
    existing_task = listening_tasks.get(websocket)
    if existing_task and not existing_task.done():
        await manager.send_message(websocket, {
            'type': 'listening_started',
            'payload': {'message': 'Voice listening is already active'}
        })
        return

    await manager.send_message(websocket, {
        'type': 'listening_started',
        'payload': {'message': 'Voice listening activated'}
    })

    async def _listening_worker():
        try:
            await handle_voice_query(websocket, payload or {})
        except asyncio.CancelledError:
            log.info("Listening worker cancelled")
        finally:
            listening_tasks.pop(websocket, None)
            try:
                await manager.send_message(websocket, {
                    'type': 'listening_stopped',
                    'payload': {'message': 'Voice listening complete'}
                })
            except Exception:
                pass

    listening_tasks[websocket] = asyncio.create_task(_listening_worker())


async def handle_stop_listening(websocket: WebSocket):
    """Stop voice listening mode"""
    task = listening_tasks.pop(websocket, None)
    if task and not task.done():
        task.cancel()

    await manager.send_message(websocket, {
        'type': 'listening_stopped',
        'payload': {'message': 'Voice listening deactivated'}
    })


async def handle_enroll_speaker(websocket: WebSocket, payload: Dict):
    """Enroll a new speaker"""
    speaker_name = payload.get('name', 'Unknown')

    await manager.send_message(websocket, {
        'type': 'enrollment_started',
        'payload': {'message': f'Enrolling speaker: {speaker_name}'}
    })

    success = await asyncio.to_thread(speaker_recognition.enroll_speaker, speaker_name)

    await manager.send_message(websocket, {
        'type': 'enrollment_complete',
        'payload': {
            'success': success,
            'speaker': speaker_name
        }
    })


async def handle_identify_speaker(websocket: WebSocket):
    """Identify current speaker"""
    await manager.send_message(websocket, {
        'type': 'identifying',
        'payload': {'message': 'Identifying speaker...'}
    })

    speaker = await asyncio.to_thread(speaker_recognition.identify_speaker)

    await manager.send_message(websocket, {
        'type': 'speaker_identified',
        'payload': {
            'speaker': speaker,
            'success': speaker is not None
        }
    })


async def handle_list_speakers(websocket: WebSocket):
    """List enrolled speakers"""
    speakers = speaker_recognition.list_speakers()

    await manager.send_message(websocket, {
        'type': 'speakers_list',
        'payload': {
            'speakers': speakers,
            'count': len(speakers)
        }
    })


async def handle_send_email(websocket: WebSocket, payload: Dict):
    """Send email using explicit payload from frontend."""
    await manager.send_message(websocket, {
        'type': 'processing',
        'payload': {'message': 'Sending email...'}
    })

    result = await gmail_service.execute('send_email', payload)
    response_text = result.get('message', 'Email request completed.')

    await manager.send_message(websocket, {
        'type': 'response',
        'payload': {
            'success': result.get('success', False),
            'response': response_text,
            'intent': IntentType.GMAIL.value,
            'action': 'send_email',
            'data': result,
            'user_id': payload.get('user_id')
        }
    })

    if tts and tts.enabled and payload.get('speak', False):
        speak_wait = payload.get('speak_wait', False)
        await asyncio.to_thread(tts.speak, response_text, speak_wait)


async def handle_gmail_status(websocket: WebSocket):
    """Return Gmail setup/authentication status."""
    await manager.send_message(websocket, {
        'type': 'gmail_status',
        'payload': gmail_service.get_status()
    })


def run_server():
    """Run the server"""
    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port,
        reload=False,
        log_level=settings.log_level.lower()
    )


if __name__ == "__main__":
    run_server()
