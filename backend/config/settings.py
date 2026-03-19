"""
Configuration settings for Jarvis Assistant
"""
import os
import platform
import shutil
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent.parent


def _detect_vscode_path() -> str:
    """Detect VS Code binary path cross-platform."""
    found = shutil.which("code")
    if found:
        return found
    # Common fallback locations
    if platform.system() == "Windows":
        candidates = [
            Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Microsoft VS Code" / "bin" / "code.cmd",
            Path(os.environ.get("PROGRAMFILES", "")) / "Microsoft VS Code" / "bin" / "code.cmd",
        ]
    elif platform.system() == "Darwin":
        candidates = [Path("/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code")]
    else:
        candidates = [Path("/usr/bin/code"), Path("/snap/bin/code")]

    for c in candidates:
        if c.exists():
            return str(c)
    return "code"  # Fallback — hope it's in PATH at runtime


def _detect_browser_binary(browser: str) -> str:
    """Check if a browser binary is available."""
    if browser == "firefox":
        names = ["firefox", "firefox.exe"]
    elif browser == "chrome":
        names = ["google-chrome", "google-chrome-stable", "chromium-browser", "chromium", "chrome", "chrome.exe"]
    else:
        return ""
    for name in names:
        if shutil.which(name):
            return name
    return ""


class Settings(BaseSettings):
    """Application settings"""

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
    )

    # API Keys
    groq_api_key: str = ""

    # Server Configuration
    host: str = "localhost"
    port: int = 8000
    frontend_port: int = 3000

    # Browser Configuration
    default_browser: str = "default"

    # VS Code Configuration
    vscode_path: str = _detect_vscode_path()
    projects_dir: str = str(Path.home() / "projects")

    # Gmail Configuration
    gmail_credentials_path: str = str(BASE_DIR / "config" / "gmail_credentials.json")
    gmail_token_path: str = str(BASE_DIR / "config" / "gmail_token.json")

    # SMTP Configuration (used for sending emails)
    smtp_enabled: str = "false"
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = ""
    smtp_use_tls: str = "true"
    smtp_use_ssl: str = "false"

    # Calendar Configuration
    calendar_storage: str = str(BASE_DIR / "data" / "calendar.db")

    # File System Configuration
    search_paths: str = f"{Path.home() / 'Documents'},{Path.home() / 'Downloads'}"
    file_index_db: str = str(BASE_DIR / "data" / "file_index.db")

    # Speech Configuration
    speech_recognition_engine: str = "google"
    tts_engine: str = "pyttsx3"
    wake_word: str = "jarvis"

    # Speaker Recognition
    speaker_model_path: str = str(BASE_DIR / "models" / "voice_models")
    enable_speaker_recognition: str = "true"

    # Logging
    log_level: str = "INFO"
    log_file: str = str(BASE_DIR / "logs" / "jarvis.log")

    # Database
    db_path: str = str(BASE_DIR / "data" / "jarvis.db")

    # Groq Model Configuration
    groq_model: str = "llama-3.3-70b-versatile"
    groq_temperature: float = 0.7
    groq_max_tokens: int = 8000

# Create global settings instance
settings = Settings()

# Parse search_paths into a list
search_paths_list = [p.strip() for p in settings.search_paths.split(",")]

# Parse enable_speaker_recognition as boolean
enable_speaker_recognition_bool = settings.enable_speaker_recognition.lower() == "true"


# Ensure required directories exist
def ensure_directories():
    """Create necessary directories if they don't exist"""
    dirs = [
        BASE_DIR / "data",
        BASE_DIR / "logs",
        BASE_DIR / "models" / "voice_models",
        BASE_DIR / "config",
    ]
    for dir_path in dirs:
        dir_path.mkdir(parents=True, exist_ok=True)


ensure_directories()
