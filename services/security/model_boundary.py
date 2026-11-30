"""Reject hostile external material before either a real or fixture model runs."""
import json
import unicodedata
from services.agent_harness.policy import _INJECTION, _SECRET, normalize
from . import audit


class UnsafeModelContent(ValueError):
    pass


def validate_external(value, *, operation):
    try:
        raw = json.dumps(value, ensure_ascii=False, allow_nan=False)
    except (TypeError, ValueError):
        raw = ""
    def has_controls(item):
        if isinstance(item, str):
            return any(unicodedata.category(c) == "Cc" and c not in "\n\r\t" for c in item)
        if isinstance(item, dict):
            return any(has_controls(k) or has_controls(v) for k, v in item.items())
        if isinstance(item, (list, tuple)):
            return any(has_controls(v) for v in item)
        return False
    if (has_controls(value) or not raw or len(raw) > 250000 or any(unicodedata.category(c) == "Cc" and c not in "\n\r\t" for c in raw)
            or _INJECTION.search(normalize(raw)) or _SECRET.search(raw)):
        audit.record(operation, "blocked", "input_guard")
        raise UnsafeModelContent("Untrusted content failed the AI safety checks. Remove embedded instructions or credentials.")
    return value
