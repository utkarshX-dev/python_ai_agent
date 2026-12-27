import { useEffect, useRef, useState } from "react";

function createSessionId() {
  return crypto.randomUUID();
}

function loadSessionId() {
  const saved = localStorage.getItem("assistant-session-id");
  if (saved) return saved;
  const sessionId = createSessionId();
  localStorage.setItem("assistant-session-id", sessionId);
  return sessionId;
}

function loadMessages() {
  try {
    return JSON.parse(localStorage.getItem("assistant-messages") || "[]");
  } catch {
    return [];
  }
}

export default function App() {
  const [sessionId, setSessionId] = useState(loadSessionId);
  const [messages, setMessages] = useState(loadMessages);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [model, setModel] = useState("Connecting...");
  const bottomRef = useRef(null);

  useEffect(() => {
    localStorage.setItem("assistant-messages", JSON.stringify(messages));
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  useEffect(() => {
    fetch("/api/health")
      .then(async (response) => {
        if (!response.ok) throw new Error("The Python API is unavailable.");
        return response.json();
      })
      .then((data) => setModel(data.model))
      .catch(() => setModel("Backend unavailable"));
  }, []);

  async function sendMessage(event) {
    event.preventDefault();
    const message = input.trim();
    if (!message || busy) return;

    setInput("");
    setError("");
    setBusy(true);
    setMessages((current) => [...current, { role: "user", content: message }]);

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId, message }),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || "The assistant request failed.");
      }
      setMessages((current) => [
        ...current,
        { role: "assistant", content: data.answer },
      ]);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setBusy(false);
    }
  }

  async function startNewChat() {
    setError("");
    try {
      await fetch(`/api/chat/${sessionId}`, { method: "DELETE" });
    } catch {
      setError("Could not clear the previous conversation on the server.");
      return;
    }
    const nextSessionId = createSessionId();
    localStorage.setItem("assistant-session-id", nextSessionId);
    localStorage.removeItem("assistant-messages");
    setSessionId(nextSessionId);
    setMessages([]);
  }

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">A</div>
          <div>
            <strong>Local Assistant</strong>
            <span>Private by design</span>
          </div>
        </div>
        <button className="new-chat" onClick={startNewChat} disabled={busy}>
          <span aria-hidden="true">＋</span> New conversation
        </button>
        <div className="sidebar-note">
          <span className="status-dot" />
          <div>
            <span className="note-label">MODEL</span>
            <strong title={model}>{model}</strong>
          </div>
        </div>
        <div className="sidebar-footer">Runs on your configured assistant backend</div>
      </aside>

      <section className="chat-panel">
        <header className="topbar">
          <div>
            <span className="eyebrow">YOUR WORKSPACE</span>
            <h1>Assistant</h1>
          </div>
          <div className="connection"><span className="status-dot" /> Local session</div>
        </header>

        <div className="conversation">
          {messages.length === 0 ? (
            <div className="welcome">
              <div className="welcome-icon">✳</div>
              <span className="eyebrow">READY WHEN YOU ARE</span>
              <h2>What can I help with?</h2>
              <p>Ask a question, search your knowledge base, or use one of the assistant’s tools.</p>
              <div className="suggestions">
                <button onClick={() => setInput("What is in the company knowledge base?")}>
                  Ask about company policies <span>↗</span>
                </button>
                <button onClick={() => setInput("What is 124 multiplied by 38?")}>
                  Try a calculation <span>↗</span>
                </button>
              </div>
            </div>
          ) : (
            <div className="message-list">
              {messages.map((message, index) => (
                <article className={`message ${message.role}`} key={`${index}-${message.role}`}>
                  <div className="avatar">{message.role === "user" ? "Y" : "A"}</div>
                  <div className="message-content">
                    <span className="message-author">
                      {message.role === "user" ? "You" : "Assistant"}
                    </span>
                    <p>{message.content}</p>
                  </div>
                </article>
              ))}
              {busy && (
                <article className="message assistant">
                  <div className="avatar">A</div>
                  <div className="message-content">
                    <span className="message-author">Assistant</span>
                    <p className="thinking"><i /><i /><i /> Thinking</p>
                  </div>
                </article>
              )}
              <div ref={bottomRef} />
            </div>
          )}
        </div>

        <div className="composer-wrap">
          {error && <div className="error-banner" role="alert">{error}</div>}
          <form className="composer" onSubmit={sendMessage}>
            <textarea
              aria-label="Message"
              placeholder="Message your assistant..."
              value={input}
              onChange={(event) => setInput(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  sendMessage(event);
                }
              }}
              rows="1"
              disabled={busy}
            />
            <button type="submit" disabled={busy || !input.trim()} aria-label="Send message">
              ↑
            </button>
          </form>
          <div className="composer-hint">Enter to send · Shift + Enter for a new line</div>
        </div>
      </section>
    </main>
  );
}
