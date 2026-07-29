from __future__ import annotations

import unittest

from app.config import AppSettings
from app.database import db
from app.main import create_app


class AiApiTestCase(unittest.TestCase):
    def setUp(self) -> None:
        settings = AppSettings(
            app_env="testing",
            debug=False,
            secret_key="test-secret",
            jwt_secret_key="test-jwt-secret-with-at-least-thirty-two-bytes",
            database_url="sqlite:///:memory:",
            cors_origins=["http://localhost:5173"],
            gemini_api_key=None,
            jwt_access_token_minutes=15,
            jwt_refresh_token_days=1,
        )
        self.app = create_app(settings)
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

        register_response = self.client.post(
            "/api/v1/auth/register",
            json={
                "email": "chat@example.com",
                "password": "StrongPass123",
                "first_name": "Chat",
                "last_name": "Owner",
            },
        )
        payload = register_response.get_json()
        self.headers = {"Authorization": f"Bearer {payload['tokens']['access_token']}"}

    def tearDown(self) -> None:
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_chat_persists_conversation_history_without_api_key(self) -> None:
        chat_response = self.client.post(
            "/api/v1/ai/chat",
            headers=self.headers,
            json={"message": "Can you analyze my spending?"},
        )

        self.assertEqual(chat_response.status_code, 200)
        chat_payload = chat_response.get_json()["chat"]
        self.assertIn("Gemini is not configured", chat_payload["message"])
        self.assertEqual(chat_payload["tool_calls"], [])

        history_response = self.client.get(
            f"/api/v1/ai/history?session_id={chat_payload['session_id']}",
            headers=self.headers,
        )
        self.assertEqual(history_response.status_code, 200)
        history_payload = history_response.get_json()
        self.assertEqual(history_payload["pagination"]["total"], 2)
        roles = [message["message_role"] for message in history_payload["messages"]]
        self.assertCountEqual(roles, ["user", "assistant"])

        sessions_response = self.client.get("/api/v1/ai/sessions", headers=self.headers)
        self.assertEqual(sessions_response.status_code, 200)
        self.assertEqual(len(sessions_response.get_json()["sessions"]), 1)

    def test_stream_chat_returns_sse_events(self) -> None:
        response = self.client.post(
            "/api/v1/ai/chat/stream",
            headers=self.headers,
            json={"message": "Stream this finance answer."},
        )

        body = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/event-stream", response.content_type)
        self.assertIn("event: session", body)
        self.assertIn("event: message", body)
        self.assertIn("event: done", body)

    def test_chat_requires_authentication(self) -> None:
        response = self.client.post("/api/v1/ai/chat", json={"message": "Hello"})

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.get_json()["error"]["code"], "authentication_required")

    def test_tools_endpoint_exposes_agent_contract(self) -> None:
        response = self.client.get("/api/v1/ai/tools", headers=self.headers)
        payload = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(payload["total"], 10)
        tool_names = {tool["name"] for tool in payload["tools"]}
        self.assertIn("search_transactions", tool_names)
        self.assertIn("detect_overspending", tool_names)
        self.assertTrue(all(tool["description"] for tool in payload["tools"]))


if __name__ == "__main__":
    unittest.main()
