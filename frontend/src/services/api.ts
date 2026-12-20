import type {
  ChatResponse,
  ChatMessage,
  Conversation,
} from "../types";

const API_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

type ConversationsResponse = {
  conversations: Conversation[];
};

type MessagesResponse = {
  conversation_id: number;
  messages: ChatMessage[];
};

async function request<T>(
  endpoint: string,
  options: RequestInit = {},
): Promise<T> {
  const response = await fetch(`${API_URL}${endpoint}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  if (!response.ok) {
    let message = `Request failed (${response.status})`;

    try {
      const data = await response.json();
      message = data.detail || data.message || message;
    } catch {
      // Keep the default error message.
    }

    throw new Error(message);
  }

  return response.json() as Promise<T>;
}

export const api = {
  health: () =>
    request<{ status: string; api: string }>("/api/health"),

  getConversations: async (): Promise<Conversation[]> => {
    const response = await request<ConversationsResponse>(
      "/api/conversations",
    );

    return response.conversations;
  },

  createConversation: (title = "New conversation") =>
    request<Conversation>("/api/conversations", {
      method: "POST",
      body: JSON.stringify({ title }),
    }),

  getMessages: async (
    conversationId: number,
  ): Promise<ChatMessage[]> => {
    const response = await request<MessagesResponse>(
      `/api/conversations/${conversationId}/messages`,
    );

    return response.messages;
  },

  sendMessage: (
    question: string,
    conversationId: number | null,
  ) =>
    request<ChatResponse>("/api/chat", {
      method: "POST",
      body: JSON.stringify({
        question,
        conversation_id: conversationId,
      }),
    }),
};