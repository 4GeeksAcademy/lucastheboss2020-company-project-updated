"""Supabase pooler settings must preserve official durable checkpoints and DB identity."""
from contextlib import contextmanager
from types import SimpleNamespace
from sqlalchemy.engine import make_url
from data.pipelines.rfp_intake.approval_graph import checkpoint_connection_url, checkpoint_saver


def test_only_supabase_transaction_endpoint_changes_to_session_mode():
    for host, original_port, expected_port in [
        ("aws-0-region.pooler.supabase.com", 6543, 5432),
        ("aws-0-region.pooler.supabase.com", 5432, 5432),
        ("localhost", 6543, 6543),
    ]:
        original = make_url(f"postgresql+psycopg2://staff@{host}:{original_port}/same_database?sslmode=require")
        result = make_url(checkpoint_connection_url(SimpleNamespace(url=original)))
        assert result.port == expected_port
        assert result.host == original.host and result.database == original.database
        assert result.username == original.username and result.query == original.query
        assert original.port == original_port


def test_saver_disables_preparation_but_keeps_durable_setup(monkeypatch):
    import psycopg
    import langgraph.checkpoint.postgres as postgres
    calls = {}
    class Connection:
        def execute(self, query):
            calls.setdefault("queries", []).append(query)
            return SimpleNamespace(fetchone=lambda: {"acquired": True})
    @contextmanager
    def connect(url, **kwargs):
        calls.update(kwargs)
        yield Connection()
    class Saver:
        def __init__(self, connection): self.conn = connection
        def setup(self): calls["setup"] = True
    monkeypatch.setattr(psycopg, "Connection", SimpleNamespace(connect=connect))
    monkeypatch.setattr(postgres, "PostgresSaver", Saver)
    engine = SimpleNamespace(dialect=SimpleNamespace(name="postgresql"), url=make_url("postgresql://staff@localhost/example"))
    with checkpoint_saver(engine) as saver:
        assert isinstance(saver, Saver)
    assert calls["prepare_threshold"] is None and calls["autocommit"] is True
    assert calls["setup"] and any("pg_advisory_unlock" in q for q in calls["queries"])
