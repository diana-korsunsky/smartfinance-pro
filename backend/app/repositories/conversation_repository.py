from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import func, select

from app.database import db
from app.models import ConversationHistory


class ConversationRepository:
    """Database access for persisted conversation memory."""

    def add(self, message: ConversationHistory) -> ConversationHistory:
        db.session.add(message)
        db.session.flush()
        return message

    def commit(self) -> None:
        db.session.commit()

    def list_messages(
        self,
        user_id: str,
        session_id: str,
        limit: int = 30,
        offset: int = 0,
    ) -> Sequence[ConversationHistory]:
        statement = (
            select(ConversationHistory)
            .where(ConversationHistory.user_id == user_id, ConversationHistory.session_id == session_id)
            .order_by(ConversationHistory.created_at.asc())
            .limit(limit)
            .offset(offset)
        )
        return db.session.execute(statement).scalars().all()

    def list_recent_messages(
        self,
        user_id: str,
        session_id: str,
        limit: int = 12,
    ) -> Sequence[ConversationHistory]:
        statement = (
            select(ConversationHistory)
            .where(ConversationHistory.user_id == user_id, ConversationHistory.session_id == session_id)
            .order_by(ConversationHistory.created_at.desc())
            .limit(limit)
        )
        messages = db.session.execute(statement).scalars().all()
        return list(reversed(messages))

    def count_messages(self, user_id: str, session_id: str) -> int:
        statement = (
            select(func.count())
            .select_from(ConversationHistory)
            .where(ConversationHistory.user_id == user_id, ConversationHistory.session_id == session_id)
        )
        return int(db.session.execute(statement).scalar_one())

    def list_sessions(self, user_id: str, limit: int = 20) -> list[dict[str, object]]:
        statement = (
            select(
                ConversationHistory.session_id,
                func.max(ConversationHistory.created_at).label("last_message_at"),
                func.count(ConversationHistory.id).label("message_count"),
            )
            .where(ConversationHistory.user_id == user_id)
            .group_by(ConversationHistory.session_id)
            .order_by(func.max(ConversationHistory.created_at).desc())
            .limit(limit)
        )
        rows = db.session.execute(statement).all()
        return [
            {
                "session_id": row.session_id,
                "last_message_at": row.last_message_at,
                "message_count": int(row.message_count),
            }
            for row in rows
        ]
