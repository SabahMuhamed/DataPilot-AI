import { useCallback, useEffect, useState } from "react";
import { api } from "../services/api";
import type { Conversation } from "../types";

export function useConversations() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversationId, setActiveConversationId] =
    useState<number | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadConversations = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);

      const data = await api.getConversations();

      setConversations(data);

      setActiveConversationId((currentId) => {
        if (
          currentId !== null &&
          data.some((item) => item.id === currentId)
        ) {
          return currentId;
        }

        return data.length > 0 ? data[0].id : null;
      });
    } catch (err) {
      console.error("Failed to load conversations:", err);

      setError(
        err instanceof Error
          ? err.message
          : "Failed to load conversations",
      );

      setConversations([]);
      setActiveConversationId(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadConversations();
  }, [loadConversations]);

  const createConversation = useCallback(async () => {
    try {
      setError(null);

      const conversation = await api.createConversation();

      setConversations((previous) => [
        conversation,
        ...previous.filter((item) => item.id !== conversation.id),
      ]);

      setActiveConversationId(conversation.id);

      return conversation;
    } catch (err) {
      console.error("Failed to create conversation:", err);

      setError(
        err instanceof Error
          ? err.message
          : "Failed to create conversation",
      );

      return null;
    }
  }, []);

  const selectConversation = useCallback((id: number) => {
    setActiveConversationId(id);
  }, []);

  return {
    conversations,
    activeConversationId,
    loading,
    error,
    setError,
    loadConversations,
    createConversation,
    selectConversation,
    setActiveConversationId,
  };
}