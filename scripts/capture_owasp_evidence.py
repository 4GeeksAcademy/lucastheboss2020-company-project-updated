"""Capture fixed localhost status/metadata only, never customer bodies or secrets."""
from datetime import datetime, timezone
import json
from pathlib import Path
import stat
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/owasp-audit/evidence/after"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    checks = [
        (8000, "/health", "GET", 200),
        (8000, "/suppliers", "GET", 401),
        (8000, "/incidents/analyses", "GET", 401),
        (8000, "/telemetry/report", "GET", 401),
        (3000, "/api/incidents/results", "GET", 401),
        (3000, "/api/incidents/results/export", "GET", 401),
        (3000, "/api/incidents/results/unknown/export", "GET", 401),
        (3000, "/api/incidents/analyze", "POST", 401),
        (3000, "/login", "GET", 200),
    ]
    rows = []
    for port, path, method, expected in checks:
        request = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method=method)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                actual = response.status
        except urllib.error.HTTPError as error:
            actual = error.code
            error.close()
        rows.append(dict(port=port, path=path, method=method, expected=expected,
                         actual=actual, passed=actual == expected))
    (OUT / "live-http.json").write_text(json.dumps({
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
        "target": "Codespace localhost application after restart",
        "body_collection": False, "checks": rows,
    }, indent=2) + "\n")
    permissions = {}
    for name in ["backend/.env", ".env.local", "mcps/.env.local", "backend/main.py", "backend", "services", "node_modules", ".venv"]:
        path = ROOT / name
        if path.exists():
            permissions[name] = oct(stat.S_IMODE(path.stat().st_mode))
    (OUT / "permissions.json").write_text(json.dumps(permissions, indent=2) + "\n")
    # Only the strict server-side audit allowlist; no general log line is copied.
    events = []
    log = Path("/tmp/trackflow-security-api.log")
    if log.exists():
        for line in log.read_text(errors="replace").splitlines():
            if '"event": "ai_security_decision"' not in line:
                continue
            try:
                row = json.loads(line[line.index("{"):])
            except (ValueError, json.JSONDecodeError):
                continue
            events.append({key: row[key] for key in ["event", "request_id", "operation", "outcome", "reason"] if key in row})
    (OUT / "live-guard-events.json").write_text(json.dumps(events[-12:], indent=2) + "\n")
    print(json.dumps({"http_checks": len(rows), "passed": sum(row["passed"] for row in rows),
                      "guard_events": len(events[-12:])}))
    if not all(row["passed"] for row in rows):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
