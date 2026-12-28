# NOVA Desktop Assistant

**Personalized AI Voice Assistant for Desktop Automation** is the academic project behind NOVA. This repository pairs the original research with a runnable demonstration. Ask NOVA to schedule a project review tomorrow at 3 PM, then request a briefing. The briefing reads the saved event from SQLite and retrieves the IEEE-format manuscript. The console shows which agents ran, what they returned, and where to inspect the result.

![NOVA console showing the agenda, linked IEEE manuscript and agent execution trace](frontend/console-preview.png)

## Run the demo

Use Python 3.11+ and Node.js 22.12+ with npm. The commands below run from the project root in PowerShell. On macOS or Linux substitute `.venv/bin/python` for the Windows interpreter path. After installation and the frontend build, typed commands in Local mode work offline.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
npm --prefix frontend ci
npm --prefix frontend run build
.\.venv\Scripts\python.exe -m backend.start
```

Open [the console](http://127.0.0.1:8000). Use `--port 8765` if port 8000 is occupied. The server serves both the compiled interface and the API on loopback. For UI development, start the backend on 8000 and run `npm --prefix frontend run dev` in another terminal. Vite proxies API calls to that backend.

### A three-command walkthrough

| Command | What to inspect |
| --- | --- |
| Schedule a project review tomorrow at 3 PM | Open **Agenda**. The review appears at 15:00 on the following day in the server’s local calendar. Repeating the same title, date, and time returns the existing event. |
| Find the IEEE paper | Open the **IEEE-format manuscript** link in the result. The API serves the bundled PDF. The library also offers editable manuscripts, report variants and presentation certificates. |
| Brief me for tomorrow | The trace lists the coordinator, Calendar and Research. The result includes tomorrow’s agenda and the IEEE manuscript. Refresh the page or open **Activity** to inspect the saved run. |

The shortcut buttons execute those commands. For a different event, type `Schedule design review 2027-01-15 at 14:30`. Local scheduling supports today, tomorrow or an ISO date with an explicit time. Browser dictation places the transcript in the command field for review. The speaker button reads the result aloud. Speech support and microphone permission depend on the browser and OS, and some browsers use a network speech service.

## How the agents work

1. **Coordinator** selects a structured action. Local mode uses a small predictable grammar. Groq mode asks the configured model for one JSON plan per submitted command.
2. **Calendar** validates the event fields, resolves dates and writes or reads the workspace calendar. A unique constraint and request IDs protect against duplicate events and repeated submissions.
3. **Research** ranks titles and descriptions in the bundled catalogue and returns document IDs. The catalogue covers 14 files. Search operates on metadata.
4. **Briefing** calls both specialists and assembles their outputs. All three routes return an execution trace. Result snapshots and events persist in `runtime/nova.sqlite3` so an old run can be inspected after later changes.

The coordinator is the only component that calls an LLM. The specialists are deterministic Python tools. Calendar actions affect NOVA’s own agenda. The academic archive contains the broader desktop integrations and experiments described in the manuscript.

### Use Groq

Start the server with `python -m backend.start --groq` using the project interpreter. Enter your own key at the hidden prompt, open the console and choose **Groq** in the planner selector. Alternatively, supply `GROQ_API_KEY` to the server process. The default model is `llama-3.3-70b-versatile`. Override it with `GROQ_MODEL` if needed. Only the command, routing instructions and reference date go to Groq. Provider failures appear in the console and the run can be retried in Local mode.

## Research and credits

The **14th International Conference on Contemporary Engineering and Technology (ICCET)** took place in Chennai on 22–23 March 2026. The supplied presentation certificates identify the paper as *Personalized AI Voice Assistant for Desktop Automation*. Academic documents are retained in their original form with consistent filenames. Some versions have different author ordering or spellings. Credit the authors as printed in the version you cite.

| Material | Files |
| --- | --- |
| IEEE-format manuscript | [PDF](research/papers/nova-ieee-manuscript.pdf) · [Editable document](research/papers/nova-ieee-manuscript.doc) |
| Journal-format manuscript | [PDF](research/papers/nova-journal-manuscript.pdf) · [Alternate PDF](research/papers/nova-journal-manuscript-alternate.pdf) · [Editable document](research/papers/nova-journal-manuscript.doc) |
| Additional manuscript | [Editable draft](research/papers/nova-manuscript-draft.doc) |
| Phase II report and slides | [Report](research/papers/nova-project-report.pdf) · [Alternate report](research/papers/nova-project-report-alternate.pdf) · [Editable report](research/papers/nova-project-report.docx) · [Presentation](research/papers/nova-presentation.pptx) |
| ICCET presentation certificates | [Srishti Jaiswal S](research/certificates/nova-iccet-2026-srishti-jaiswal-s.png) · [Amirthavalli S](research/certificates/nova-iccet-2026-amirthavalli-s.png) · [Yuvashree P](research/certificates/nova-iccet-2026-yuvashree-p.png) · [Joncy P](research/certificates/nova-iccet-2026-joncy-p.png) |

The original checkout is preserved on `archive/original-main` at `023f08c`. The demo on `main` uses the name NOVA throughout. Results reported in the papers refer to the academic implementation.

## Code and verification

- [API and persistence](backend/main.py) handles workspace state, idempotent command execution and document downloads. Interactive API documentation is at [localhost:8000/docs](http://127.0.0.1:8000/docs).
- [Planning and specialist actions](backend/agents.py) contains the local grammar, Groq client, calendar validation, metadata ranking and briefing logic.
- [Research catalogue](backend/library.py) maps named resources to their bundled files.
- [React console](frontend/src/App.jsx) provides the command interface, voice controls, agenda, library and run history.

Run `python -m backend.verify` in the project environment for a fixed-date scheduling check, replay and duplicate handling, invalid-input checks, a joint briefing, and a catalogue-file check. It uses an isolated temporary database. The optional `--groq` flag sends exactly three example commands on a successful run and stops on the first failure. It prompts privately for a key if necessary.
