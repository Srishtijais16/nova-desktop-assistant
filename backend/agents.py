"""Planner and specialist tools for a single-user desktop workspace."""
import json
import os
import re
from datetime import date, datetime, timedelta
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .library import DOCUMENTS

MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
SCHEDULE = re.compile(
    r"(?:schedule|add|book|create)\s+(?:an?\s+)?(.+?)\s+(?:on\s+)?"
    r"(today|tomorrow|\d{4}-\d{2}-\d{2})\s+at\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)?[.!?]?", re.I)
HELP = "Try “Schedule a project review tomorrow at 3 PM”, “Find the IEEE paper”, or “Brief me for tomorrow”."
ACTIONS = {"schedule", "agenda", "research", "brief", "clarify"}

class ProviderError(Exception):
    pass

def local_plan(command, today):
    match = SCHEDULE.fullmatch(command.strip())
    if match:
        title, day, hour, minute, period = match.groups()
        hour, minute = int(hour), int(minute or 0)
        if minute > 59 or (period and not 1 <= hour <= 12) or hour > 23:
            return {"action": "clarify"}
        if period:
            hour = hour % 12 + 12 * (period.lower() == "pm")
        return {"action": "schedule", "title": title, "day": day.lower(), "time": f"{hour:02}:{minute:02}"}
    query = command.lower()
    day = "tomorrow" if "tomorrow" in query else "today"
    if re.match(r"(schedule|book|add|create)\b", query):
        return {"action": "clarify"}
    if "brief" in query:
        return {"action": "brief", "day": day}
    if any(word in query for word in ("calendar", "agenda", "meetings", "schedule")):
        return {"action": "agenda", "day": day}
    if re.search(r"\b(papers?|ieee|journal|research|reports?|certificates?|presentations?|slides?|manuscript)\b", query):
        return {"action": "research", "query": command}
    return {"action": "clarify"}

def groq_plan(command, today):
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise ProviderError("Groq is not configured. Select Local or set GROQ_API_KEY on the server.")
    instruction = (
        f"Today is {today}. Return one JSON object. Choose action schedule, agenda, research, brief, or clarify. "
        "For schedule require a user-supplied event title, date and time; never guess missing fields. "
        "Return title (without command verbs), day (today, tomorrow or YYYY-MM-DD), time (24h HH:MM). "
        "For agenda or brief return day, default today. A brief combines calendar and project research. "
        "For research return query as short document search keywords. For unsupported requests return clarify."
    )
    payload = dict(model=MODEL, temperature=0, max_tokens=160, response_format={"type":"json_object"},
                   messages=[{"role":"system","content":instruction},{"role":"user","content":command}])
    req = Request("https://api.groq.com/openai/v1/chat/completions",
                  data=json.dumps(payload).encode(), headers={"Authorization": "Bearer "+key,
                  "Content-Type":"application/json","User-Agent":"NOVA-Desktop/2.0"})
    try:
        with urlopen(req, timeout=12) as response:
            content = json.load(response)["choices"][0]["message"]["content"]
        plan = json.loads(content)
        if not isinstance(plan,dict) or plan.get("action") not in ACTIONS:
            raise ValueError()
        return plan
    except HTTPError as e:
        raise ProviderError(f"Groq returned HTTP {e.code}. Check the server credential and model, or select Local.") from None
    except (URLError, TimeoutError, KeyError, ValueError, IndexError, TypeError):
        raise ProviderError("Groq did not return a usable plan. Try again or select Local.") from None

def resolve_day(value, today):
    if value == "today":
        return today
    if value == "tomorrow":
        return today + timedelta(days=1)
    return date.fromisoformat(value)

def lookup(query):
    words = set(re.findall(r"[a-z0-9]+", query.lower()))
    words -= set("find show open get me the for a an my of on to nova please".split())
    def rank(doc):
        field = (doc["title"]+" "+doc["kind"]+" "+doc["description"]).lower()
        return sum(3 if w in doc["title"].lower() else 1 for w in words if w.rstrip("s") in field)
    return [d["id"] for d in sorted(DOCUMENTS, key=rank, reverse=True) if rank(d)][:4]

def agenda(db, day):
    return [dict(row) for row in db.execute("SELECT * FROM events WHERE day=? ORDER BY time, title",(str(day),))]

def execute(db, plan, today):
    action = plan["action"]
    trace = [{"agent":"Coordinator","detail":"Selected "+action+" route"}]
    result = {"trace":trace,"documents":[],"events":[],"answer":HELP,"action":action}
    if action in {"schedule","agenda","brief"}:
        try:
            day = resolve_day(plan.get("day"), today)
        except (ValueError,TypeError):
            result["answer"] = "Please give a valid calendar date, such as tomorrow or 2027-01-15."
            return result
        if action == "schedule":
            title, at = plan.get("title"), plan.get("time")
            if not isinstance(title,str) or not 1 <= len(title.strip()) <= 120 or not isinstance(at,str) or not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d",at):
                return result
            title = " ".join(title.split())
            cursor = db.execute("INSERT OR IGNORE INTO events(title,day,time) VALUES(?,?,?)",(title,str(day),at))
            saved = cursor.rowcount == 1
            result["answer"] = f"{'Scheduled' if saved else 'Already scheduled'}: {title} on {day:%d %b %Y} at {at}."
            trace.append({"agent":"Calendar","detail":"Saved event to SQLite" if saved else "Matched existing event"})
        else:
            trace.append({"agent":"Calendar","detail":f"Read agenda for {day}"})
        result["events"] = agenda(db,day)
        if action != "schedule":
            count = len(result["events"])
            result["answer"] = f"{day:%A, %d %B}: {count} scheduled event{'s' if count != 1 else ''}."
    if action in {"brief","research"}:
        query = plan.get("query","") if action=="research" else "IEEE manuscript"
        docs = lookup(query) if isinstance(query,str) else []
        if action == "brief":
            docs = docs[:1]
        result["documents"] = docs
        trace.append({"agent":"Research","detail":f"Retrieved {len(docs)} catalogue match(es)"})
        if action=="brief":
            result["answer"] += " The IEEE manuscript is attached for preparation."
        else:
            result["answer"] = f"Found {len(docs)} matching research item(s)." if docs else "No matching documents in the project library."
    return result
