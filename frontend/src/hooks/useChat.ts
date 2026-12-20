
import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../services/api";
import type {
  ChatMessage,
  ChatResponse,
  TokenUsage,
  ToolCall,
  Visualizations,
} from "../types";

export type ChatEntry = {
  id: string;
  role: "user" | "assistant";
  content: string;
  created_at: string;
  visualizations?: Visualizations;
  tool_calls?: ToolCall[];
  token_usage?: TokenUsage;
};

export function useChat(
  conversationId: number | null,
  onConversationCreated?: (id: number) => void,
) {
  const [messages, setMessages] = useState<ChatEntry[]>([]);
  const [loading, setLoading] = useState(false);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const requestId = useRef(0);

  const loadMessages = useCallback(async () => {
    if (!conversationId) {
      setMessages([]);
      return;
    }

    const currentRequest = ++requestId.current;

    try {
      setLoading(true);
      setError(null);

      const data: ChatMessage[] = await api.getMessages(conversationId);

      if (currentRequest !== requestId.current) return;

      setMessages(
        data.map((message) => ({
          id: String(message.id),
          role: message.role,
          content: message.content,
          created_at: message.created_at,

          // Restore saved charts, tables, KPIs and attention items.
          visualizations: message.visualizations ?? undefined,
        })),
      );
    } catch (err) {
      if (currentRequest !== requestId.current) return;

      setError(
        err instanceof Error ? err.message : "Failed to load messages",
      );
    } finally {
      if (currentRequest === requestId.current) {
        setLoading(false);
      }
    }
  }, [conversationId]);

  useEffect(() => {
    void loadMessages();

    return () => {
      requestId.current += 1;
    };
  }, [loadMessages]);

  const sendMessage = useCallback(
    async (question: string) => {
      const trimmedQuestion = question.trim();

      if (!trimmedQuestion || sending) return;

      setError(null);
      setSending(true);

      const temporaryId = `user-${Date.now()}`;
      const now = new Date().toISOString();

      setMessages((previous) => [
        ...previous,
        {
          id: temporaryId,
          role: "user",
          content: trimmedQuestion,
          created_at: now,
        },
      ]);

      try {
        const response: ChatResponse = await api.sendMessage(
          trimmedQuestion,
          conversationId,
        );

        if (
          conversationId === null ||
          response.conversation_id !== conversationId
        ) {
          onConversationCreated?.(response.conversation_id);
        }

        setMessages((previous) => [
          ...previous,
          {
            id: `assistant-${Date.now()}`,
            role: "assistant",
            content: response.answer,
            created_at: new Date().toISOString(),
            visualizations: response.visualizations,
            tool_calls: response.tool_calls,
            token_usage: response.token_usage,
          },
        ]);

        return response;
      } catch (err) {
        setError(
          err instanceof Error ? err.message : "Failed to send message",
        );

        setMessages((previous) =>
          previous.filter((message) => message.id !== temporaryId),
        );

        return null;
      } finally {
        setSending(false);
      }
    },
    [conversationId, onConversationCreated, sending],
  );

  return {
    messages,
    setMessages,
    loading,
    sending,
    error,
    setError,
    sendMessage,
    loadMessages,
  };
}
