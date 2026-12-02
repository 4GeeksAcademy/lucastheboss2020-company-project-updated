"""The operator rehearsal must never grant access or touch ordinary requests implicitly."""
import json
from types import SimpleNamespace
import pytest
from scripts import prepare_presentation_demo as demo


def test_staff_access_requires_explicit_operator_flag():
    with pytest.raises(RuntimeError, match="Explicit approval"):
        demo.prepare(None, "owner@example.com", False)


def test_rehearsal_refuses_non_presentation_records(tmp_path, monkeypatch):
    monkeypatch.setattr(demo, "STATE_DIR", tmp_path)
    (tmp_path / "request.json").write_text(json.dumps({"ticket_id": "sample", "headers": {}}))
    (tmp_path / "reviewers.json").write_text("{}")
    response = SimpleNamespace(raise_for_status=lambda: None, json=lambda: {"original_filename": "customer.pdf"})
    client = SimpleNamespace(get=lambda *args, **kwargs: response)
    with pytest.raises(RuntimeError, match="non-presentation"):
        demo.run(client)
