"""Optional local LLM adapter for Ollama and OpenAI-compatible local servers."""
import json
import os
from typing import Dict, List, Optional
from urllib.error import URLError
from urllib.request import Request, urlopen


def _enabled() -> bool:
    return os.environ.get("LOCAL_LLM_ENABLED", "true").strip().lower() not in {
        "0", "false", "no", "off",
    }


def _api() -> str:
    return os.environ.get("LOCAL_LLM_API", "ollama").strip().lower()


def _base_url() -> str:
    return os.environ.get("LOCAL_LLM_URL", "http://localhost:11434").rstrip("/")


def _timeout() -> float:
    try:
        return max(1.0, float(os.environ.get("LOCAL_LLM_TIMEOUT", "90")))
    except ValueError:
        return 90.0


def _chat_url() -> str:
    base = _base_url()
    if _api() == "ollama":
        return base if base.endswith("/api/chat") else f"{base}/api/chat"
    if base.endswith("/chat/completions"):
        return base
    return f"{base}/chat/completions" if base.endswith("/v1") else f"{base}/v1/chat/completions"


def describe() -> str:
    if not _enabled():
        return "disabled"
    return f"{_api()} at {_base_url()} ({os.environ.get('LOCAL_LLM_MODEL', 'llama3.2:3b')})"


def _request(url: str, payload: Optional[Dict[str, object]] = None, timeout: float = 3.0) -> Dict[str, object]:
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Accept": "application/json"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    request = Request(url, data=body, headers=headers)
    with urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def available() -> bool:
    if not _enabled():
        return False
    if _api() == "ollama":
        url = _base_url()
        url = url if url.endswith("/api/tags") else f"{url}/api/tags"
    else:
        url = _base_url()
        url = f"{url}/models" if url.endswith("/v1") else f"{url}/v1/models"
    try:
        _request(url)
        return True
    except (OSError, ValueError, URLError):
        return False


def generate(messages: List[Dict[str, str]]) -> Optional[str]:
    if not _enabled():
        return None

    model = os.environ.get("LOCAL_LLM_MODEL", "llama3.2:3b")
    if _api() == "ollama":
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": 0.1},
        }
    else:
        payload = {
            "model": model,
            "messages": messages,
            "temperature": 0.1,
            "stream": False,
        }

    try:
        result = _request(_chat_url(), payload, _timeout())
        if _api() == "ollama":
            message = result.get("message", {})
            text = message.get("content", "") if isinstance(message, dict) else ""
        else:
            choices = result.get("choices", [])
            choice = choices[0] if isinstance(choices, list) and choices else {}
            message = choice.get("message", {}) if isinstance(choice, dict) else {}
            text = message.get("content", "") if isinstance(message, dict) else ""
        return text.strip() if isinstance(text, str) and text.strip() else None
    except Exception as exc:
        print(f"[llm] local model request failed: {exc}")
        return None
