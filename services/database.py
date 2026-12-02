import os
import logging
import re
from collections.abc import Generator

from sqlalchemy import Engine, event
from sqlalchemy.engine import make_url
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from backend.storage import db as tinydb_client, users_table as tinydb_users

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL must be configured before starting the inventory service")

def connection_arguments(database_url):
    # Psycopg 3 defaults to preparing after five executions. Transaction poolers
    # can switch server sessions, so repeated durable writes must opt out.
    # This changes no credentials, TLS settings, transaction boundaries or data.
    if make_url(database_url).drivername == "postgresql+psycopg":
        return {"prepare_threshold": None}
    return {}


_engine_options: dict[str, object] = {"pool_pre_ping": True, "connect_args": connection_arguments(DATABASE_URL)}
if DATABASE_URL.startswith("sqlite"):
    _engine_options["connect_args"] = {"check_same_thread": False}
    if DATABASE_URL in {"sqlite://", "sqlite:///:memory:"}:
        _engine_options["poolclass"] = StaticPool

engine: Engine = create_engine(DATABASE_URL, **_engine_options)


def database_error_metadata(error):
    """Only driver categories; never SQL, parameters, URLs or raw error text."""
    adapter = re.match(r"can't adapt type ['\"]([A-Za-z_][A-Za-z0-9_.]{0,79})['\"]", str(error))
    return {"driver_type": type(error).__name__,
            "sqlstate": getattr(error, "pgcode", None) or getattr(error, "sqlstate", None),
            "adapter_type": adapter.group(1) if adapter else None}


@event.listens_for(engine, "handle_error")
def _report_database_failure(context):
    metadata = database_error_metadata(context.original_exception)
    logging.getLogger(__name__).warning("Database operation failed: driver_type=%s sqlstate=%s adapter_type=%s",
                                       metadata["driver_type"], metadata["sqlstate"], metadata["adapter_type"])

if DATABASE_URL.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def _enable_sqlite_foreign_keys(connection, _record) -> None:
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


def create_db_and_tables() -> None:
    from services import models as inventory_models

    tables = [inventory_models.SKU.__table__, inventory_models.StockEntry.__table__, inventory_models.StockExit.__table__]
    SQLModel.metadata.create_all(engine, tables=tables)


def get_db() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
