"""Validation and submission for chat-widget inquiries and quote requests."""
import re
from typing import Any, Dict

from Connection import notifier
from Database import store

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def _text(value: Any, limit: int, multiline: bool = False) -> str:
    text = str(value or "")
    text = _CONTROL_RE.sub("", text)
    if not multiline:
        text = " ".join(text.split())
    return text.strip()[:limit]


def submit(session_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
    if _text(data.get("website"), 200):
        return {"ok": False, "errors": {"spam": "Unable to submit this request."}}

    name = _text(data.get("name"), 100)
    email = _text(data.get("email"), 254).lower()
    phone = _text(data.get("phone"), 25)
    service = _text(data.get("service"), 100)
    details = _text(data.get("details"), 2000, multiline=True)
    is_quote = data.get("is_quote") is True
    errors = {}

    if len(name) < 2:
        errors["name"] = "Please enter your name."
    if email and not _EMAIL_RE.fullmatch(email):
        errors["email"] = "Please enter a valid email address."
    if phone and len(re.sub(r"\D", "", phone)) < 7:
        errors["phone"] = "Please enter a valid phone number."
    if not email and not phone:
        errors["contact"] = "Please provide an email address or phone number."
    if len(details) < 10:
        errors["details"] = "Please provide at least 10 characters of project details."
    if data.get("consent") is not True:
        errors["consent"] = "Please agree to the privacy notice before submitting."
    if errors:
        return {"ok": False, "errors": errors}

    inquiry_id = store.save_inquiry(
        session_id,
        name,
        email,
        phone,
        service,
        details,
        is_quote,
        True,
    )
    lead = {
        "id": inquiry_id,
        "name": name,
        "email": email,
        "phone": phone,
        "service": service,
        "details": details,
        "is_quote": is_quote,
    }
    delivered = notifier.notify(lead)
    message = (
        "Thank you. Your request has been sent to the Technoshine team."
        if delivered
        else "Thank you. Your request has been recorded. For the quickest reply, "
        "you can also email contactus@technoshineph.com."
    )
    return {
        "ok": True,
        "message": message,
        "delivery_status": "sent" if delivered else "saved",
    }
