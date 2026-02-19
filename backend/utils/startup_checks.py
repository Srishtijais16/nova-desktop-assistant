"""
Startup validation checks for production (cross-platform)
"""
import platform
import shutil
from pathlib import Path
from backend.config.settings import settings
from backend.utils.logger import log
from backend.utils.validators import validate_groq_api_key

_PLATFORM = platform.system()  # "Linux", "Windows", "Darwin"


def check_groq_api_key() -> bool:
    """Check if Groq API key is configured"""
    if not settings.groq_api_key:
        log.error("GROQ_API_KEY is not set in environment")
        return False

    if not validate_groq_api_key(settings.groq_api_key):
        log.error("GROQ_API_KEY format is invalid")
        return False

    log.info("Groq API key validated")
    return True


def check_directories() -> bool:
    """Check if required directories exist"""
    required_dirs = [
        Path(settings.calendar_storage).parent,
        Path(settings.log_file).parent,
        Path(settings.speaker_model_path),
    ]

    for dir_path in required_dirs:
        if not dir_path.exists():
            log.warning(f"Creating missing directory: {dir_path}")
            dir_path.mkdir(parents=True, exist_ok=True)

    log.info("Required directories checked")
    return True


def _find_any(names: list[str]) -> bool:
    """Return True if any of the given binary names exist in PATH."""
    return any(shutil.which(n) for n in names)


def check_browser() -> bool:
    """Check if default browser is available (cross-platform)"""
    browser = settings.default_browser

    if browser in ("default", ""):
        log.info("Browser set to system default")
        return True

    if browser == "firefox":
        names = ["firefox", "firefox.exe"]
    elif browser == "chrome":
        if _PLATFORM == "Windows":
            names = ["chrome.exe", "chrome"]
        elif _PLATFORM == "Darwin":
            names = ["chromium"]
            # Also check the macOS app bundle
            mac_chrome = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
            if mac_chrome.exists():
                log.info("Browser 'chrome' available (macOS app bundle)")
                return True
        else:
            names = ["google-chrome", "google-chrome-stable", "chromium-browser", "chromium"]
    else:
        # Unknown browser name — user knows what they configured
        log.warning(f"Unknown browser '{browser}' — cannot verify availability")
        return True

    if _find_any(names):
        log.info(f"Browser '{browser}' available")
        return True

    log.warning(f"Browser '{browser}' not found in PATH (tried: {', '.join(names)})")
    return False


def check_vscode() -> bool:
    """Check if VS Code is available (cross-platform)"""
    # The configured vscode_path may already be a full path (from auto-detection)
    vscode = settings.vscode_path
    if shutil.which(vscode):
        log.info("VS Code available")
        return True

    # Check common names across platforms
    if _find_any(["code", "code.cmd", "code-insiders"]):
        log.info("VS Code available (alternative name)")
        return True

    log.warning("VS Code (code) not found in PATH")
    return False


def run_startup_checks(strict: bool = False) -> bool:
    """
    Run all startup checks

    Args:
        strict: If True, fail on any check failure

    Returns:
        True if all checks pass (or not strict mode)
    """
    log.info("=" * 60)
    log.info("Running startup checks...")
    log.info(f"Platform: {_PLATFORM}")
    log.info("=" * 60)

    checks = {
        "Groq API Key": check_groq_api_key(),
        "Directories": check_directories(),
        "Browser": check_browser(),
        "VS Code": check_vscode(),
    }

    failed = [name for name, passed in checks.items() if not passed]

    if failed:
        log.warning(f"Failed checks: {', '.join(failed)}")
        if strict:
            log.error("Startup checks failed in strict mode")
            return False
    else:
        log.info("All startup checks passed")

    log.info("=" * 60)
    return True
