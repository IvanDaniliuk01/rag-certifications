import type { AskRequest, AskResponse, Message } from "./types";

const RAG_URL: string = import.meta.env.VITE_RAG_URL ?? "http://localhost:8003";

export async function askQuestion(
  question: string,
  history: Message[],
): Promise<AskResponse> {
  const payload: AskRequest = {
    question,
    history: history.map((m) => ({ role: m.role, content: m.content })),
  };

  const response = await fetch(`${RAG_URL}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(`rag-service ${response.status}: ${text}`);
  }

  return (await response.json()) as AskResponse;
}
