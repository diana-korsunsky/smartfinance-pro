import { useEffect, useRef, useState, type FormEvent } from "react";

import { DataState } from "../components/DataState";
import { MessageContent } from "../components/MessageContent";
import { PageHeader } from "../components/PageHeader";
import { useAuth } from "../hooks/useAuth";
import { aiApi } from "../services/apiClient";
import type { ChatMessage, ChatSession } from "../types/api";
import { formatDate } from "../utils/formatters";

type UiMessage = {
  id: string;
  role: "user" | "assistant" | "tool";
  content: string;
};

export function AiChatPage() {
  const { token } = useAuth();
  const [message, setMessage] = useState("");
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [messages, setMessages] = useState<UiMessage[]>([]);
  const [toolCalls, setToolCalls] = useState<Record<string, unknown>[]>([]);
  const [loadingSessions, setLoadingSessions] = useState(true);
  const [streaming, setStreaming] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const messageEndRef = useRef<HTMLDivElement | null>(null);

  async function loadSessions() {
    if (!token) {
      return;
    }
    setLoadingSessions(true);
    try {
      const response = await aiApi.getSessions(token);
      setSessions(response.sessions);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to load chat sessions.");
    } finally {
      setLoadingSessions(false);
    }
  }

  useEffect(() => {
    loadSessions();
  }, [token]);

  useEffect(() => {
    messageEndRef.current?.scrollIntoView({ behavior: streaming ? "smooth" : "auto", block: "end" });
  }, [messages, toolCalls.length, streaming]);

  async function loadHistory(nextSessionId: string) {
    if (!token) {
      return;
    }
    setError(null);
    const response = await aiApi.getHistory(token, nextSessionId);
    const historyMessages = response.messages;
    setSessionId(nextSessionId);
    setMessages(
      historyMessages
        .filter((item) => item.message_role !== "tool")
        .map((item) => ({
          id: item.id,
          role: item.message_role,
          content: item.content
        }))
    );
    setToolCalls(extractToolCallsFromHistory(historyMessages));
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token || !message.trim() || streaming) {
      return;
    }

    const userMessage: UiMessage = { id: createId(), role: "user", content: message.trim() };
    const assistantId = createId();
    setMessages((current) => [...current, userMessage, { id: assistantId, role: "assistant", content: "" }]);
    setMessage("");
    setToolCalls([]);
    setStreaming(true);
    setError(null);

    try {
      let assistantText = "";
      await aiApi.streamChat(token, userMessage.content, sessionId, {
        onSession: (nextSessionId) => setSessionId(nextSessionId),
        onToolCall: (toolCall) => setToolCalls((current) => [...current, toolCall]),
        onMessage: (content) => {
          assistantText += content;
          setMessages((current) =>
            current.map((item) => (item.id === assistantId ? { ...item, content: item.content + content } : item))
          );
        },
        onError: (streamError) => {
          assistantText = streamError;
          setError(streamError);
          setMessages((current) =>
            current.map((item) => (item.id === assistantId ? { ...item, content: streamError } : item))
          );
        },
        onDone: () => undefined
      });
      if (!assistantText.trim()) {
        const fallback = "The assistant did not return text. Check the backend AI configuration and try again.";
        setError(fallback);
        setMessages((current) =>
          current.map((item) => (item.id === assistantId ? { ...item, content: fallback } : item))
        );
      }
      await loadSessions();
    } catch (caught) {
      const fallback = caught instanceof Error ? caught.message : "Unable to stream assistant response.";
      setError(fallback);
      setMessages((current) =>
        current.map((item) => (item.id === assistantId ? { ...item, content: fallback } : item))
      );
    } finally {
      setStreaming(false);
    }
  }

  function startNewSession() {
    setSessionId(null);
    setMessages([]);
    setToolCalls([]);
    setError(null);
  }

  return (
    <main className="page-content">
      <PageHeader
        eyebrow="AI Agent"
        title="Finance assistant"
        description="Ask natural-language finance questions and watch tool execution stream into the conversation."
        actions={
          <button type="button" className="secondary-button" onClick={startNewSession}>
            New chat
          </button>
        }
      />

      <section className="chat-layout">
        <aside className="panel session-panel">
          <div className="panel-heading">
            <h2>Sessions</h2>
            <span>{sessions.length}</span>
          </div>
          <DataState loading={loadingSessions} empty={!loadingSessions && sessions.length === 0} />
          <div className="session-list">
            {sessions.map((session) => (
              <button
                type="button"
                key={session.session_id}
                className={session.session_id === sessionId ? "session-item session-item--active" : "session-item"}
                onClick={() => loadHistory(session.session_id)}
              >
                <strong>{session.message_count} messages</strong>
                <span>{formatDate(session.last_message_at)}</span>
              </button>
            ))}
          </div>
        </aside>

        <section className="panel chat-panel" aria-label="AI chat">
          <div className="message-list">
            <DataState empty={messages.length === 0} emptyMessage="Start a conversation." />
            {messages.map((item) => (
              <article className={`message-bubble message-bubble--${item.role}`} key={item.id}>
                <span>{item.role}</span>
                <MessageContent content={item.content} fallback={streaming && item.role === "assistant" ? "Thinking..." : ""} />
              </article>
            ))}
            <div ref={messageEndRef} />
          </div>

          {toolCalls.length > 0 ? (
            <div className="tool-call-strip" aria-label="Tool calls">
              <strong>Tool steps</strong>
              {toolCalls.map((toolCall, index) => (
                <span key={`${String(toolCall.name ?? "tool")}-${index}`}>
                  <small>{index + 1}</small>
                  {String(toolCall.name ?? "tool")}
                </span>
              ))}
            </div>
          ) : null}

          {error ? <div className="form-error">{error}</div> : null}

          <form className="chat-form" onSubmit={handleSubmit}>
            <textarea
              required
              rows={3}
              value={message}
              onChange={(event) => setMessage(event.target.value)}
            />
            <button type="submit" className="primary-button" disabled={streaming}>
              {streaming ? "Streaming" : "Send"}
            </button>
          </form>
        </section>
      </section>
    </main>
  );
}

function createId(): string {
  return typeof crypto !== "undefined" && "randomUUID" in crypto
    ? crypto.randomUUID()
    : `${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

function extractToolCallsFromHistory(messages: ChatMessage[]): Record<string, unknown>[] {
  return messages
    .filter((item) => item.message_role === "tool")
    .map((item) => ({
      name: item.tool_name ?? "tool",
      arguments: item.metadata_json?.["arguments"] ?? null
    }));
}
