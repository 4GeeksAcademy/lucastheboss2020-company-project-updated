"""Durable fanout across the Celery/API boundary, without a second broker."""
import json
from datetime import datetime
from sqlalchemy import Column, JSON, text
from sqlmodel import SQLModel, Field, Session, select
from services.rfp_intake.models import Ticket, now


class RfpArrival(SQLModel, table=True):
    __tablename__ = "realtime_rfp_arrival"
    event_id: int | None = Field(default=None, primary_key=True)
    ticket_id: str = Field(unique=True, index=True)
    owner_id: str = Field(index=True)
    payload: dict = Field(sa_column=Column(JSON, nullable=False))
    created_at: datetime = Field(default_factory=now)


def record_arrival(engine, ticket_id, run_token):
    with Session(engine) as db:
        # Serialize ID allocation through commit: a cursor cannot skip a slower
        # transaction whose identity sequence was allocated before another commit.
        if engine.dialect.name == "postgresql":
            db.exec(text("SELECT pg_advisory_xact_lock(10001001)"))
        ticket = db.exec(select(Ticket).where(Ticket.ticket_id == ticket_id).with_for_update()).first()
        if not ticket or ticket.run_token != run_token or ticket.processing_state != "running":
            return False
        if db.exec(select(RfpArrival).where(RfpArrival.ticket_id == ticket_id)).first():
            return False
        db.add(RfpArrival(ticket_id=ticket_id, owner_id=ticket.owner_id, payload={
            "ticket_id": ticket_id, "rfp_id": ticket.rfp_id, "status": "analyzing",
            "created_at": ticket.created_at.isoformat(),
        }))
        db.commit()
        return True


def arrivals(engine, owner_id, after, limit=100):
    with Session(engine) as db:
        rows = db.exec(select(RfpArrival).where(
            RfpArrival.owner_id == owner_id, RfpArrival.event_id > after,
        ).order_by(RfpArrival.event_id).limit(limit)).all()
        return [(row.event_id, row.payload) for row in rows]


def latest(engine, owner_id):
    with Session(engine) as db:
        return db.exec(select(RfpArrival.event_id).where(RfpArrival.owner_id == owner_id)
                       .order_by(RfpArrival.event_id.desc()).limit(1)).first() or 0


def frame(event, payload, identifier=None):
    prefix = f"id: {identifier}\n" if identifier is not None else ""
    return prefix + f"event: {event}\ndata: {json.dumps(payload, separators=(',', ':'))}\n\n"
