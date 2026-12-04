"""JSON file storage. No database.

- Knowledge base: Database/knowledge.json (read-only, reloaded automatically when you edit the file).
- Everything the assistant records is appended, one JSON object per line, to files in Database/data/
  (or the folder in DATA_DIR):
      conversations.jsonl   every visitor message and assistant reply
      inquiries.jsonl       quotation requests and inquiries (your leads)
      feedback.jsonl        helpful / not helpful ratings
      events.jsonl          chat opened
  These are plain text: open them in any editor, back them up by copying the folder.
"""
import json
import os
import threading
from collections import Counter, OrderedDict, deque
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
KNOWLEDGE_PATH = HERE / "knowledge.json"

_lock = threading.Lock()
_kb = {"mtime": None, "config": None, "entries": []}
_history = OrderedDict()  # session_id -> deque of recent messages (kept in memory for the AI's context)
_MAX_SESSIONS = 500
_next_inquiry_id = 1


def data_dir():
    return Path(os.environ.get("DATA_DIR", str(HERE / "data")))


def describe():
    return f"JSON files in {data_dir()}"


def _file(name):
    return data_dir() / f"{name}.jsonl"


def _now():
    return datetime.now().isoformat(timespec="seconds")


def _append(name, record):
    with _lock:
        with _file(name).open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def _read(name):
    path = _file(name)
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass  # ignore a half-written line
    return out


def init_db():
    """Create the data folder and load the knowledge base."""
    global _next_inquiry_id
    data_dir().mkdir(parents=True, exist_ok=True)
    _next_inquiry_id = max([r.get("id", 0) for r in _read("inquiries")] or [0]) + 1
    load_config()


def _reload_if_changed():
    mtime = KNOWLEDGE_PATH.stat().st_mtime
    if _kb["mtime"] != mtime:
        config = json.loads(KNOWLEDGE_PATH.read_text(encoding="utf-8"))
        _kb.update(mtime=mtime, config=config, entries=[
            {**e, "slug": e["id"]} for e in config["entries"] if e.get("approved", 1)
        ])


def load_config():
    _reload_if_changed()
    return _kb["config"]


def all_knowledge():
    _reload_if_changed()
    return _kb["entries"]


def log_message(session_id, role, message, intent=None, answered=None):
    message = message[:2000]
    _append("conversations", {"time": _now(), "session": session_id, "role": role, "message": message,
                              "intent": intent, "answered": answered})
    with _lock:
        q = _history.setdefault(session_id, deque(maxlen=12))
        _history.move_to_end(session_id)
        q.append({"role": role, "message": message})
        while len(_history) > _MAX_SESSIONS:
            _history.popitem(last=False)


def history(session_id, limit=6):
    with _lock:
        return list(_history.get(session_id, []))[-limit:]


def save_inquiry(session_id, name, email, phone, service, details, is_quote, consent):
    global _next_inquiry_id
    with _lock:
        inquiry_id = _next_inquiry_id
        _next_inquiry_id += 1
    _append("inquiries", {"id": inquiry_id, "time": _now(), "session": session_id, "name": name, "email": email,
                          "phone": phone, "service": service, "details": details, "is_quote": bool(is_quote),
                          "consent": bool(consent)})
    return inquiry_id


def save_feedback(session_id, rating, comment):
    _append("feedback", {"time": _now(), "session": session_id, "rating": int(rating),
                         "comment": (comment or "")[:500]})


def log_event(session_id, name):
    _append("events", {"time": _now(), "session": session_id, "name": name})


def stats():
    """Success metrics from plan section 9, computed from the JSON files."""
    conv = _read("conversations")
    inquiries = _read("inquiries")
    feedback = _read("feedback")
    events = _read("events")

    sessions = {r["session"] for r in conv}
    answered = sum(1 for r in conv if r["role"] == "assistant" and r.get("answered") == 1)
    unanswered = sum(1 for r in conv if r["role"] == "assistant" and r.get("answered") == 0)
    helpful = sum(1 for r in feedback if r["rating"] == 1)
    top = Counter(r["message"].strip().lower() for r in conv if r["role"] == "user").most_common(10)

    missed, last_user = [], {}
    for r in conv:  # a missed question = the visitor message right before an unanswered assistant reply
        if r["role"] == "user":
            last_user[r["session"]] = r
        elif r.get("answered") == 0 and r["session"] in last_user:
            missed.append({"message": last_user[r["session"]]["message"], "created_at": r["time"]})
    return {
        "chat_opens": len({r["session"] for r in events if r["name"] == "chat_opened"}),
        "conversations": len(sessions),
        "questions_answered": answered,
        "questions_unanswered": unanswered,
        "inquiries_submitted": len(inquiries),
        "quotation_requests": sum(1 for r in inquiries if r.get("is_quote")),
        "conversion_rate": round(len(inquiries) / len(sessions), 3) if sessions else 0,
        "satisfaction": round(helpful / len(feedback), 3) if feedback else None,
        "top_questions": [{"message": m, "n": n} for m, n in top],
        "unanswered_questions": missed[::-1][:20],
    }
