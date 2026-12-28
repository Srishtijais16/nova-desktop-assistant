"""Start the local console, optionally prompting privately for a Groq key."""
import argparse
import getpass
import os

import uvicorn

from .library import ROOT

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run NOVA Desktop Assistant")
    parser.add_argument("--groq", action="store_true", help="Prompt for a temporary Groq key")
    parser.add_argument("--port", default=8000, type=int)
    args = parser.parse_args()
    if not (ROOT/"frontend/dist/index.html").exists():
        parser.exit(1, "Build the UI first: npm --prefix frontend ci && npm --prefix frontend run build\n")
    if args.groq and not os.getenv("GROQ_API_KEY"):
        os.environ["GROQ_API_KEY"] = getpass.getpass("Groq API key (hidden): ").strip()
    uvicorn.run("backend.main:app", host="127.0.0.1", port=args.port)
