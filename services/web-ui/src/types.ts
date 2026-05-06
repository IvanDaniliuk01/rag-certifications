export type Role = "user" | "assistant";

export interface Citation {
  page_number: number;
  snippet: string;
  score: number;
  source: string;
}

export interface Message {
  role: Role;
  content: string;
  citations?: Citation[];
}

export interface AskRequest {
  question: string;
  history: { role: Role; content: string }[];
}

export interface AskResponse {
  answer: string;
  sources: Citation[];
}
