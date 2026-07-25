from __future__ import annotations

from collections.abc import Sequence
from uuid import uuid4

from app.models import ConversationHistory, User
from app.repositories import ConversationRepository


class ConversationService:
    """Persists and retrieves user-specific chat memory."""

    def __init__(self, conversation_repository: ConversationRepository | None = None) -> None:
        self.conversation_repository = conversation_repository or ConversationRepository()

    def create_session_id(self) -> str:
        return str(uuid4())

    def add_message(
        self,
        actor: User,
        session_id: str,
        role: str,
        content: str,
        tool_name: str | None = None,
        metadata: dict[str, object] | None = None,
    ) -> ConversationHistory:
        message = ConversationHistory(
            user_id=actor.id,
            session_id=session_id,
            message_role=role,
            content=content,
            tool_name=tool_name,
            metadata_json=metadata,
        )
        self.conversation_repository.add(message)
        self.conversation_repository.commit()
        return message

    def get_history(
        self,
        actor: User,
        session_id: str,
        limit: int = 30,
        offset: int = 0,
    ) -> tuple[Sequence[ConversationHistory], int]:
        normalized_limit = min(max(limit, 1), 100)
        normalized_offset = max(offset, 0)
        messages = self.conversation_repository.list_messages(
            actor.id,
            session_id,
            normalized_limit,
            normalized_offset,
        )
        total = self.conversation_repository.count_messages(actor.id, session_id)
        return messages, total

    def get_recent_context(self, actor: User, session_id: str, limit: int = 12) -> Sequence[ConversationHistory]:
        normalized_limit = min(max(limit, 1), 30)
        return self.conversation_repository.list_recent_messages(actor.id, session_id, normalized_limit)

    def list_sessions(self, actor: User, limit: int = 20) -> list[dict[str, object]]:
        normalized_limit = min(max(limit, 1), 100)
        return self.conversation_repository.list_sessions(actor.id, normalized_limit)
