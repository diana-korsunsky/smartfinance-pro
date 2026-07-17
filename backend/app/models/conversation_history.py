from __future__ import annotations

from sqlalchemy import CheckConstraint, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import db
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class ConversationHistory(UUIDPrimaryKeyMixin, TimestampMixin, db.Model):
    """Persisted chat memory for later agent context."""

    __tablename__ = "conversation_history"
    __table_args__ = (
        CheckConstraint("message_role in ('system', 'user', 'assistant', 'tool')", name="conversation_role_valid"),
    )

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    session_id: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    message_role: Mapped[str] = mapped_column(String(30), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    tool_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    token_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    metadata_json: Mapped[dict[str, object] | None] = mapped_column(JSON, nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="conversation_history")

    def __repr__(self) -> str:
        return f"<ConversationHistory role={self.message_role!r} session={self.session_id!r}>"
