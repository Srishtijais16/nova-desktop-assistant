# Jarvis Assistant — Cross-Platform Audit & Fix Report

## Overview

A comprehensive audit was performed across the entire Jarvis codebase (backend
services, frontend, configuration, Docker infrastructure). The project was
originally written **on Linux for Linux** — many file paths, binary names, and
system commands were hardcoded for that single platform.

This document lists every issue found and the fix applied. The goal was to make
the codebase run correctly on **Linux, macOS, and Windows**, and to produce
**production-quality Docker images**.

---

## 1. Configuration — `backend/config/settings.py`

### Issues
| # | Issue | Severity |
|---|-------|----------|
| 1 | `vscode_path` defaulted to `/usr/bin/code` — doesn't exist on Windows/macOS | High |
| 2 | No browser binary auto-detection; assumed `firefox` in PATH | Medium |
| 3 | Hardcoded paths like `/usr/bin/chromedriver`, `/usr/bin/geckodriver` | Medium |

### Fixes
- Added `_detect_vscode_path()` — uses `shutil.which("code")` first, then tries
  platform-specific fallback locations (Windows `LOCALAPPDATA`, macOS
  `/Applications/`, Linux `/usr/bin` and `/snap/bin`).
- Added `_detect_browser_binary()` — checks platform-appropriate binary names
  for Firefox and Chrome.
- Changed `default_browser` default from `"firefox"` to `"default"` (uses
  Python's `webbrowser` module, which is inherently cross-platform).
- Removed all hardcoded absolute paths.

---

## 2. Environment Template — `.env.example`

### Issues
| # | Issue | Severity |
|---|-------|----------|
| 1 | **Real Groq API key was committed** (`gsk_olJj...`) | Critical |
| 2 | Paths used `/home/user/` — meaningless on Windows | Medium |
| 3 | `DEFAULT_BROWSER=firefox` assumed Linux | Low |

### Fixes
- Replaced API key with `your_groq_api_key_here`.
- Changed `DEFAULT_BROWSER=default`.
- Changed `VSCODE_PATH=code` (let auto-detection handle it).
- Kept `/home/user/` placeholders (setup scripts replace them per-platform).

---

## 3. System Service — `backend/services/system_service.py`

### Issues
| # | Issue | Severity |
|---|-------|----------|
| 1 | `get_system_stats()` used `psutil.disk_usage("/")` — fails on Windows (no `/` mount) | High |
| 2 | `take_screenshot()` tried Linux-only tools (`gnome-screenshot`, `scrot`) on all platforms | High |
| 3 | Volume control called `pactl`/`amixer` regardless of OS | High |

### Fixes
- `get_system_stats()`: Uses `SYSTEMDRIVE` env var on Windows, `/` on Unix.
- `take_screenshot()`: Linux tries `gnome-screenshot` → `scrot` → ImageMagick
  `import` → `PIL.ImageGrab`; Windows/macOS use `PIL.ImageGrab` directly.
- Volume control: Separate methods per platform:
  - **Linux**: `pactl` (PulseAudio/PipeWire) → `amixer` (ALSA) fallback.
  - **Windows**: `nircmd` → PowerShell COM interop fallback.
  - **macOS**: `osascript` AppleScript.

---

## 4. Browser Service — `backend/services/browser_service.py`

### Issues
| # | Issue | Severity |
|---|-------|----------|
| 1 | `_open_in_browser()` hardcoded `['firefox']` and `['google-chrome']` subprocess names | High |
| 2 | Chrome fallback only tried `chromium-browser` (Debian name), missed Windows/macOS | High |
| 3 | `_parse_url()` blindly appended `.com` to any unrecognized query | Medium |

### Fixes
- Added `_find_browser_binary()` method that checks platform-specific binary
  names using `shutil.which()`:
  - Firefox: `firefox`, `firefox.exe`
  - Chrome (Linux): `google-chrome`, `google-chrome-stable`, `chromium-browser`, `chromium`
  - Chrome (Windows): `chrome.exe`, `chrome`
  - Chrome (macOS): checks `/Applications/Google Chrome.app/...` path, `chromium`
- `_open_in_browser()` now: if `default` → `webbrowser.open()` directly;
  otherwise tries detected binary, falls back to `webbrowser.open()`.
- `_parse_url()` now only appends `.com` when the query has no dots (i.e., no TLD).

---

## 5. Startup Checks — `backend/utils/startup_checks.py`

### Issues
| # | Issue | Severity |
|---|-------|----------|
| 1 | `check_browser()` only checked `"firefox"` and `"google-chrome"` / `"chromium-browser"` | High |
| 2 | `check_vscode()` only checked `shutil.which("code")` — misses `code.cmd` on Windows | Medium |
| 3 | No handling of `default_browser = "default"` (always tried binary lookup) | Medium |

### Fixes
- `check_browser()`: Returns True immediately for `"default"`. Otherwise checks
  platform-appropriate binary names (same lists as browser service).
- `check_vscode()`: Checks the configured `settings.vscode_path` first, then
  falls back to `["code", "code.cmd", "code-insiders"]`.
- Logs the detected platform at startup for debugging.

---

## 6. VS Code Service — `backend/services/vscode_service.py`

### Issues
| # | Issue | Severity |
|---|-------|----------|
| 1 | `_scan_projects()` only searched Unix-style dirs (`~/projects`, `~/workspace`, `~/dev`, etc.) | Medium |
| 2 | No Windows-specific project locations | Medium |

### Fixes
- Added Windows-specific scan directories:
  - `~/source/repos` (Visual Studio default)
  - `~/Documents/GitHub` (GitHub Desktop default)
  - `~/Documents/Visual Studio 2022/Projects`
- Existing Unix paths (`~/projects`, `~/workspace`, `~/dev`, `~/code`, `~/git`,
  `~/Documents/projects`) are still scanned on all platforms (they work fine
  via `pathlib.Path` even on Windows).

---

## 7. Frontend WebSocket — `frontend/src/services/websocket.js`

### Issues
| # | Issue | Severity |
|---|-------|----------|
| 1 | WebSocket URL hardcoded to `ws://localhost:8000/ws` | High |
| 2 | Doesn't work behind reverse proxy (Docker/nginx) | High |
| 3 | No way to override URL via environment | Medium |

### Fixes
- Added `_defaultWsUrl()` function that:
  1. Checks `import.meta.env.VITE_WS_URL` (Vite env var override).
  2. Falls back to `${proto}//${window.location.host}/ws` — dynamically uses
     the current page's protocol (ws/wss) and host, which works behind nginx.
- In Docker, the nginx proxy handles `/ws` → `backend:8000/ws`, so the frontend
  automatically connects to the right place with no configuration needed.

---

## 8. Dockerfile.backend

### Issues
| # | Issue | Severity |
|---|-------|----------|
| 1 | Single-stage build — compiler toolchain (`gcc`, `g++`) left in final image | Medium |
| 2 | Installed `firefox-esr` + `geckodriver` (~400MB bloat, not needed at runtime) | High |
| 3 | Ran as root | High |
| 4 | Health check used `python -c "import requests; ..."` — fragile, slow | Medium |
| 5 | Copied `.env.example` as `.env` into image — secrets shouldn't be baked in | High |

### Fixes
- **Multi-stage build**: Stage 1 (`deps`) installs gcc and compiles wheels;
  Stage 2 (`runtime`) copies only the built packages.
- **Removed Firefox/geckodriver** entirely — the backend uses `webbrowser.open()`
  which talks to the host display, not a headless browser.
- **Non-root user**: Created `jarvis` user/group, all files owned by it.
- **Health check**: Uses `curl -sf http://localhost:8000/health` (curl is a small
  runtime dependency already installed).
- **No `.env` baked in**: The `docker-compose.yml` uses `env_file: .env` to
  inject secrets at runtime.

### Size Impact
- Before: ~1.2 GB (python + firefox-esr + geckodriver + gcc)
- After: ~350 MB (python-slim + runtime libs only)

---

## 9. Dockerfile.frontend

### Issues
| # | Issue | Severity |
|---|-------|----------|
| 1 | Used `node:18-alpine` (Node 18 is approaching EOL) | Low |
| 2 | `HEALTHCHECK` used `wget --spider` which may not be in all nginx-alpine images | Low |

### Fixes
- Updated to `node:20-alpine` (LTS until April 2026).
- Used `nginx:1.25-alpine` with pinned version.
- Health check uses `wget -qO /dev/null` (wget is included in alpine by default).
- Added `RUN rm -rf /usr/share/nginx/html/*` before copy to ensure clean state.

---

## 10. docker-compose.yml

### Issues
| # | Issue | Severity |
|---|-------|----------|
| 1 | Used deprecated `version: '3.8'` key | Low |
| 2 | `depends_on` was a simple list (no health condition) — frontend could start before backend is ready | Medium |
| 3 | Orphaned named volumes (`data:`, `logs:`, `models:`, `config:`) defined at bottom but bind mounts used above | Medium |
| 4 | Health check used `curl` but backend Dockerfile didn't install it | Medium |
| 5 | No resource limits | Low |
| 6 | No logging configuration | Low |
| 7 | Hardcoded port `3000:80` — not configurable | Low |
| 8 | Only passed a few env vars manually instead of using `env_file` | Medium |

### Fixes
- Removed deprecated `version` key.
- `depends_on` now uses `condition: service_healthy` so frontend waits for
  backend health check to pass.
- Removed orphaned `volumes:` block (we use bind mounts `./data:/app/data`).
- Backend Dockerfile now installs `curl`, matching the health check.
- Added `env_file: .env` to backend so ALL env vars are passed automatically.
- Added resource limits (`memory`, `cpus`) via `deploy.resources.limits`.
- Added JSON-file logging with rotation (`max-size: 10m`, `max-file: 3`).
- Frontend port now configurable via `FRONTEND_PORT` env var (defaults to 3000).

---

## 11. nginx.conf

### Issues
| # | Issue | Severity |
|---|-------|----------|
| 1 | `server_name localhost` — rejects requests with other Host headers | Medium |
| 2 | API proxy set WebSocket headers (`Upgrade`, `Connection`) even for REST calls | Low |
| 3 | No static asset caching headers | Medium |
| 4 | Missing security headers (CSP, Referrer-Policy) | Medium |
| 5 | `proxy_read_timeout 86400` missing `s` suffix (still works but inconsistent) | Low |
| 6 | No `gzip_vary`, `gzip_proxied`, `gzip_comp_level`, or `gzip_min_length` | Low |

### Fixes
- Changed `server_name` to `_` (accepts any Host header).
- Separated API proxy (REST) from WebSocket proxy — REST location no longer sends
  Upgrade/Connection headers.
- Added static asset caching: `expires 30d` + `Cache-Control: public, immutable`
  for JS, CSS, images, fonts.
- Added security headers: `Referrer-Policy`, `Content-Security-Policy`.
- Added `proxy_send_timeout 86400s` for WebSocket (both read and send).
- Improved gzip config with `gzip_vary`, `gzip_proxied any`, `gzip_comp_level 6`,
  `gzip_min_length 256`, and `image/svg+xml` type.
- Added `location ~ /\.` block to deny access to hidden files.

---

## 12. .dockerignore

### Issues
| # | Issue | Severity |
|---|-------|----------|
| 1 | Excluded `frontend/dist/` and `frontend/build/` — these are needed during Docker build | High |
| 2 | Excluded `scripts/` — not harmful but unnecessary exclusion | Low |

### Fixes
- Removed `frontend/dist/` and `frontend/build/` exclusions (the frontend
  Dockerfile copies `frontend/` source and builds inside the container).
- Added `.conda/` and `Thumbs.db` to exclusions.
- Added explanatory comment about why `frontend/dist/` is NOT excluded.

---

## Summary of All Files Modified

| File | Change Type |
|------|-------------|
| `backend/config/settings.py` | Rewritten — cross-platform auto-detection |
| `.env.example` | Fixed — removed real API key, cross-platform defaults |
| `backend/services/system_service.py` | Rewritten — full cross-platform support |
| `backend/services/browser_service.py` | Fixed — cross-platform browser detection |
| `backend/utils/startup_checks.py` | Rewritten — cross-platform binary checks |
| `backend/services/vscode_service.py` | Fixed — Windows project scan dirs |
| `frontend/src/services/websocket.js` | Fixed — dynamic WS URL |
| `Dockerfile.backend` | Rewritten — multi-stage, non-root, lean |
| `Dockerfile.frontend` | Rewritten — Node 20, proper health check |
| `docker-compose.yml` | Rewritten — health conditions, env_file, limits |
| `nginx.conf` | Rewritten — caching, security, proper proxy |
| `.dockerignore` | Fixed — allow frontend source, add OS junk |

---

## Running with Docker

```bash
# 1. Copy and configure environment
cp .env.example .env
# Edit .env — add your GROQ_API_KEY

# 2. Build and start
docker compose up --build

# 3. Access
# Frontend: http://localhost:3000
# Backend API: http://localhost:3000/api/
# WebSocket: ws://localhost:3000/ws
```

## Running Locally (without Docker)

```bash
# Backend
cd /path/to/jarvis
export PYTHONPATH=$(pwd)   # or set PYTHONPATH=%cd% on Windows
python backend/main.py

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
```
