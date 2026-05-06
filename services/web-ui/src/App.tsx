import { useEffect, useRef, useState, type FormEvent } from "react";
import { askQuestion } from "./api";
import type { Message } from "./types";

const STORAGE_KEY = "chat-history";

function loadHistory(): Message[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? (parsed as Message[]) : [];
  } catch {
    return [];
  }
}

function saveHistory(messages: Message[]): void {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(messages));
}

export default function App() {
  const [messages, setMessages] = useState<Message[]>(() => loadHistory());
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const listRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    saveHistory(messages);
    listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: "smooth" });
  }, [messages]);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    const question = input.trim();
    if (!question || loading) return;

    setError(null);
    setInput("");
    const userMsg: Message = { role: "user", content: question };
    const nextMessages = [...messages, userMsg];
    setMessages(nextMessages);
    setLoading(true);

    try {
      // Mandamos el historial PREVIO (sin la pregunta actual) para que el LLM
      // tenga contexto de turnos anteriores.
      const response = await askQuestion(question, messages);
      const assistantMsg: Message = {
        role: "assistant",
        content: response.answer,
        citations: response.sources,
      };
      setMessages([...nextMessages, assistantMsg]);
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Error desconocido";
      setError(msg);
    } finally {
      setLoading(false);
    }
  }

  function handleClear() {
    setMessages([]);
    setError(null);
    localStorage.removeItem(STORAGE_KEY);
  }

  return (
    <div className="app">
      <header className="header">
        <h1>RAG · Certificaciones</h1>
        <button className="btn-secondary" onClick={handleClear} disabled={loading}>
          Limpiar conversación
        </button>
      </header>

      <div className="messages" ref={listRef}>
        {messages.length === 0 && (
          <div className="empty">
            Hola. Hacé una pregunta sobre el documento de la certificación.
          </div>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`message message-${m.role}`}>
            <div className="bubble">
              <div className="content">{m.content}</div>
              {m.citations && m.citations.length > 0 && (
                <details className="citations">
                  <summary>{m.citations.length} fuente(s)</summary>
                  <ul>
                    {m.citations.map((c, j) => (
                      <li key={j}>
                        <strong>pág. {c.page_number}</strong>{" "}
                        <span className="score">({c.score.toFixed(3)})</span>
                        <div className="snippet">{c.snippet}</div>
                      </li>
                    ))}
                  </ul>
                </details>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="message message-assistant">
            <div className="bubble loading">Pensando…</div>
          </div>
        )}
      </div>

      {error && <div className="error">⚠ {error}</div>}

      <form className="composer" onSubmit={handleSubmit}>
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Escribí tu pregunta y presioná Enter…"
          rows={2}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              handleSubmit(e as unknown as FormEvent);
            }
          }}
        />
        <button type="submit" disabled={loading || !input.trim()}>
          Enviar
        </button>
      </form>
    </div>
  );
}
