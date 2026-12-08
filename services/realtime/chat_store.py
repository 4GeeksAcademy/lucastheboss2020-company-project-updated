"""Owner-scoped durable sessions; raw history never creates resource grants."""
from datetime import datetime, timedelta
from uuid import uuid4
from sqlalchemy import update, or_, func
from sqlmodel import SQLModel, Field, Session, select
from services.rfp_intake.models import now


class ChatSession(SQLModel, table=True):
    __tablename__ = "realtime_chat_session"
    session_id: str = Field(default_factory=lambda: str(uuid4()), primary_key=True)
    agent_id: str = "first_line_cx"
    user_id: str = Field(index=True)
    client_id: str
    status: str = "active"
    created_at: datetime = Field(default_factory=now)
    generation_id: str | None = None
    lease_until: datetime | None = None


class ChatMessage(SQLModel, table=True):
    __tablename__ = "realtime_chat_message"
    message_id: str = Field(default_factory=lambda: str(uuid4()), primary_key=True)
    session_id: str = Field(foreign_key="realtime_chat_session.session_id", index=True)
    role: str
    text: str = ""
    status: str = "completed"
    sequence: int = 0
    created_at: datetime = Field(default_factory=now)


class ChatStore:
    def __init__(self, engine):
        self.engine = engine

    def create(self, user_id):
        # The current API authenticates staff, not individual customers. No
        # customer identity or order permissions may be inferred from chat input.
        with Session(self.engine) as db:
            row = ChatSession(user_id=user_id, client_id="trackflow-staff")
            db.add(row); db.commit(); db.refresh(row)
            return row.model_dump(exclude={"lease_until", "generation_id"})

    def owned(self, identifier, owner):
        with Session(self.engine) as db:
            return db.exec(select(ChatSession).where(ChatSession.session_id == identifier,
                                                     ChatSession.user_id == owner)).first()

    def snapshot(self, identifier, owner):
        row = self.owned(identifier, owner)
        if not row:
            return None
        with Session(self.engine) as db:
            expired = db.exec(update(ChatSession).where(ChatSession.session_id == identifier,
                ChatSession.user_id == owner, ChatSession.lease_until < now()).values(
                    generation_id=None, lease_until=None, status="interrupted"))
            if expired.rowcount:
                db.exec(update(ChatMessage).where(ChatMessage.session_id == identifier,
                        ChatMessage.status == "streaming").values(status="interrupted"))
                db.commit()
                row = db.get(ChatSession, identifier)
            messages = db.exec(select(ChatMessage).where(ChatMessage.session_id == identifier)
                               .order_by(ChatMessage.created_at, ChatMessage.message_id)).all()
            return {"session_id": identifier, "thread_id": identifier, "status": row.status,
                    "generation_id": row.generation_id,
                    "messages": [m.model_dump(exclude={"session_id", "created_at"}) for m in messages]}

    def begin(self, identifier, owner, text):
        generation = str(uuid4())
        with Session(self.engine) as db:
            count = db.exec(select(func.count()).select_from(ChatMessage).where(ChatMessage.session_id == identifier)).one()
            if count >= 200:
                return None
            changed = db.exec(update(ChatSession).where(
                ChatSession.session_id == identifier, ChatSession.user_id == owner,
                or_(ChatSession.generation_id == None, ChatSession.lease_until < now()),
            ).values(generation_id=generation, lease_until=now()+timedelta(seconds=150), status="active"))
            if changed.rowcount != 1:
                db.rollback(); return None
            # Recover an unfinished reply after a process crash without losing it.
            db.exec(update(ChatMessage).where(ChatMessage.session_id == identifier,
                    ChatMessage.status == "streaming").values(status="interrupted"))
            user = ChatMessage(session_id=identifier, role="user", text=text)
            reply = ChatMessage(session_id=identifier, role="assistant", status="streaming")
            db.add(user); db.add(reply); db.commit(); db.refresh(reply); db.refresh(user)
            return generation, reply.message_id, user.message_id

    def save(self, identifier, generation, message_id, text, sequence, status="streaming"):
        with Session(self.engine) as db:
            row = db.exec(select(ChatSession).where(ChatSession.session_id == identifier).with_for_update()).first()
            if not row or row.generation_id != generation:
                return False
            message = db.get(ChatMessage, message_id)
            message.text, message.sequence, message.status = text, sequence, status
            db.add(message)
            if status != "streaming":
                row.generation_id = None
                row.lease_until = None
                row.status = "interrupted" if status == "interrupted" else "active"
                db.add(row)
            db.commit()
            return True


def create_tables(engine):
    SQLModel.metadata.create_all(engine, tables=[ChatSession.__table__, ChatMessage.__table__])
