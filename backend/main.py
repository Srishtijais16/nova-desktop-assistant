"""NOVA's local API and built web client. Run from the repository root."""
import json
import os
import sqlite3
from contextlib import asynccontextmanager, closing
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit
from uuid import UUID

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .agents import MODEL, ProviderError, execute, groq_plan, local_plan
from .library import DOCUMENTS, ROOT

DB = Path(os.getenv("NOVA_DB", ROOT / "runtime" / "nova.sqlite3"))
SCHEMA = """
CREATE TABLE IF NOT EXISTS events(
 id INTEGER PRIMARY KEY, title TEXT COLLATE NOCASE NOT NULL, day TEXT NOT NULL,
 time TEXT NOT NULL, UNIQUE(title,day,time));
CREATE TABLE IF NOT EXISTS runs(
 id TEXT PRIMARY KEY, created TEXT NOT NULL, command TEXT NOT NULL,
 mode TEXT NOT NULL, result TEXT NOT NULL);
"""

def connect():
    db = sqlite3.connect(DB, timeout=15)
    db.row_factory = sqlite3.Row
    return db

@asynccontextmanager
async def lifespan(app):
    DB.parent.mkdir(parents=True, exist_ok=True)
    with closing(connect()) as db:
        db.executescript(SCHEMA)
    yield

app = FastAPI(title="NOVA Desktop Assistant", version="2.0", lifespan=lifespan)

@app.middleware("http")
async def local_origin(request:Request, call_next):
    origin = request.headers.get("origin")
    if request.method=="POST" and origin and urlsplit(origin).netloc != request.headers.get("host"):
        return JSONResponse({"detail":"Use the local NOVA console."},status_code=403)
    return await call_next(request)

class Command(BaseModel):
    command: str = Field(min_length=1,max_length=600)
    mode: Literal["local","groq"] = "local"
    request_id: UUID

def unpack(row):
    return {"id":row["id"],"created":row["created"],"command":row["command"],
            "mode":row["mode"],**json.loads(row["result"])}

@app.get("/api/workspace")
def workspace():
    with closing(connect()) as db:
        events=[dict(r) for r in db.execute("SELECT * FROM events ORDER BY day,time,title")]
        runs=[unpack(r) for r in db.execute("SELECT * FROM runs ORDER BY rowid DESC LIMIT 40")]
    return dict(today=date.today().isoformat(), events=events, runs=runs, documents=DOCUMENTS,
                groq=bool(os.getenv("GROQ_API_KEY")), model=MODEL)

@app.get("/api/library/{doc_id}")
def document(doc_id:str):
    item = next((d for d in DOCUMENTS if d["id"]==doc_id),None)
    if item is None:
        raise HTTPException(404,"Document not found")
    return FileResponse(ROOT/"research"/item["path"])

@app.post("/api/commands")
def run(body:Command):
    command = body.command.strip()
    if not command:
        raise HTTPException(422,"Enter a command.")
    run_id=str(body.request_id)
    today=date.today()
    def existing(db):
        row=db.execute("SELECT * FROM runs WHERE id=?",(run_id,)).fetchone()
        if row and (row["command"]!=command or row["mode"]!=body.mode):
            raise HTTPException(409,"Request ID is already in use.")
        return unpack(row) if row else None
    with closing(connect()) as db:
        prior=existing(db)
        if prior:
            return prior
        try:
            plan=groq_plan(command,today) if body.mode=="groq" else local_plan(command,today)
        except ProviderError as e:
            raise HTTPException(502,str(e)) from None
        with db:
            db.execute("BEGIN IMMEDIATE")
            prior=existing(db)
            if prior:
                return prior
            result=execute(db,plan,today)
            created=datetime.now(timezone.utc).isoformat()
            db.execute("INSERT INTO runs VALUES(?,?,?,?,?)",
                       (run_id,created,command,body.mode,json.dumps(result)))
            return dict(id=run_id,created=created,command=command,mode=body.mode,**result)

if (ROOT/"frontend/dist/index.html").exists():
    app.mount("/",StaticFiles(directory=ROOT/"frontend/dist",html=True),name="console")
