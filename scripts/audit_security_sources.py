"""Redacted tracked-source audit. Never emit matching credentials or file contents."""
from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path
import re
import subprocess

PATTERNS = {
    "private_key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "provider_key": re.compile(r"(?<![\w-])(?:sk-(?:proj-|ant-)?[A-Za-z0-9_-]{24,}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|re_[A-Za-z0-9]{25,})"),
    "credential_url": re.compile(r"(?:postgres(?:ql)?|rediss?)://[^\s:/]+:[^\s@]{10,}@"),
}
RUNTIME = re.compile(r"^(?:\.next/|dist/|services/agent_harness/runtime/)|(?:^|/)\.env(?:\.local)?$")
PLACEHOLDER = re.compile(r"^(?:test|fixture|synthetic|explicit-test|example|dummy|change[-_ ]?me|your[-_ ]|not[-_ ]|replace[-_ ])", re.I)


def inspect_text(name, text):
    findings = []
    for rule, pattern in PATTERNS.items():
        for match in pattern.finditer(text):
            findings.append({"path": name, "line": text[:match.start()].count("\n") + 1, "rule": rule})
    # Python literals supplement provider-prefix detection. Tests may use clearly
    # synthetic credentials, but actual provider/private-key signatures above are
    # still detected even in tests and docs.
    if name.endswith(".py") and not name.startswith(("tests/", "backend/tests/")) and "/tests/" not in name:
        try:
            tree = ast.parse(text)
        except SyntaxError:
            return findings + [{"path": name, "line": 1, "rule": "unparsed_python"}]
        for node in ast.walk(tree):
            candidates = []
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant):
                candidates = [(t.id, node.value.value) for t in node.targets if isinstance(t, ast.Name)]
            elif isinstance(node, ast.keyword) and isinstance(node.value, ast.Constant):
                candidates = [(node.arg or "", node.value.value)]
            for key, value in candidates:
                if re.fullmatch(r"(?i)(?:api_?key|jwt_secret_key|client_secret|access_token|password)", key) and isinstance(value, str) and len(value) >= 12 and not PLACEHOLDER.match(value):
                    findings.append({"path": name, "line": node.lineno, "rule": "credential_literal"})
    return findings


def audit(root):
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0")
    findings, artifacts = [], []
    scanned = 0
    for name in filter(None, tracked):
        if RUNTIME.search(name):
            artifacts.append(name)
            continue
        path = root / name
        if not path.is_file() or path.stat().st_size > 2_000_000:
            continue
        if path.suffix.lower() in {".png", ".jpg", ".pdf", ".pack", ".gz", ".sqlite", ".db", ".csv"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeError:
            continue
        scanned += 1
        findings.extend(inspect_text(name, text))
    return {"scope": "current tracked UTF-8 source up to 2 MB; not Git history or external vaults",
            "files_scanned": scanned, "credential_findings": findings, "tracked_private_or_runtime_artifacts": artifacts,
            "limitations": "Pattern and Python-literal review is not proof that every arbitrary-format secret is absent. Binary datasets, Git history and provider consoles require separate review."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = audit(Path(__file__).resolve().parents[1])
    text = json.dumps(result, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    return int(bool(result["credential_findings"] or result["tracked_private_or_runtime_artifacts"]))


if __name__ == "__main__":
    raise SystemExit(main())
