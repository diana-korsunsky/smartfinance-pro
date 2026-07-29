from __future__ import annotations

from marshmallow import fields, validate

from app.schemas.base import BaseSchema


def _serialize_datetime(value: object) -> str | None:
    if value is None:
        return None
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return str(value)


def _read_field(source: object, field_name: str) -> object:
    if isinstance(source, dict):
        return source.get(field_name)
    return getattr(source, field_name, None)


class ChatRequestSchema(BaseSchema):
    message = fields.String(required=True, validate=validate.Length(min=1, max=4000))
    session_id = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=80))


class ChatResponseSchema(BaseSchema):
    session_id = fields.String(required=True)
    message = fields.String(required=True)
    tool_calls = fields.List(fields.Dict())


class ConversationMessageSchema(BaseSchema):
    id = fields.String(required=True)
    session_id = fields.String(required=True)
    message_role = fields.String(required=True)
    content = fields.String(required=True)
    tool_name = fields.String(allow_none=True)
    metadata_json = fields.Dict(allow_none=True)
    created_at = fields.Function(lambda message: _serialize_datetime(_read_field(message, "created_at")))


class ChatHistoryQuerySchema(BaseSchema):
    session_id = fields.String(required=True, validate=validate.Length(max=80))
    limit = fields.Integer(load_default=30, validate=validate.Range(min=1, max=100))
    offset = fields.Integer(load_default=0, validate=validate.Range(min=0))


class ChatHistoryResponseSchema(BaseSchema):
    messages = fields.List(fields.Nested(ConversationMessageSchema))
    pagination = fields.Dict(required=True)


class ChatSessionSchema(BaseSchema):
    session_id = fields.String(required=True)
    last_message_at = fields.Function(lambda session: _serialize_datetime(_read_field(session, "last_message_at")))
    message_count = fields.Integer(required=True)


class ChatSessionsResponseSchema(BaseSchema):
    sessions = fields.List(fields.Nested(ChatSessionSchema))


class AgentToolSchema(BaseSchema):
    name = fields.String(required=True)
    description = fields.String(required=True)
    parameters_json_schema = fields.Dict(required=True)


class AgentToolsResponseSchema(BaseSchema):
    tools = fields.List(fields.Nested(AgentToolSchema))
    total = fields.Integer(required=True)
