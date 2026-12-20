
import { useCallback, useEffect, useState } from "react";
import Sidebar from "./components/layout/Sidebar";
import Topbar from "./components/layout/Topbar";
import ChatLayout from "./components/layout/ChatLayout";
import { useConversations } from "./hooks/useConversations";
import { useChat } from "./hooks/useChat";
import { api } from "./services/api";

export default function App() {
  const {
    conversations,
    activeConversationId,
    loading: conversationsLoading,
    createConversation,
    selectConversation,
    setActiveConversationId,
    loadConversations,
  } = useConversations();

  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false);
  const [backendOnline, setBackendOnline] = useState(false);

  const handleConversationCreated = useCallback(
    (id: number) => {
      setActiveConversationId(id);
      void loadConversations();
    },
    [setActiveConversationId, loadConversations],
  );

  const {
    messages,
    loading: messagesLoading,
    sending,
    error,
    setError,
    sendMessage,
  } = useChat(activeConversationId, handleConversationCreated);

  useEffect(() => {
    let mounted = true;

    const checkBackend = async () => {
      try {
        await api.health();
        if (mounted) setBackendOnline(true);
      } catch {
        if (mounted) setBackendOnline(false);
      }
    };

    void checkBackend();

    return () => {
      mounted = false;
    };
  }, []);

  const handleNewChat = useCallback(async () => {
    setError(null);
    await createConversation();
  }, [createConversation, setError]);

  const handleSend = useCallback(
    (message: string) => {
      void sendMessage(message);
    },
    [sendMessage],
  );

  const activeConversation = conversations.find(
    (conversation) => conversation.id === activeConversationId,
  );

  const title = activeConversation?.title || "New chat";

  return (
    <div className="flex h-dvh min-h-0 w-full overflow-hidden bg-white text-slate-900">
      <Sidebar
        conversations={conversations}
        activeConversationId={activeConversationId}
        collapsed={sidebarCollapsed}
        mobileOpen={mobileSidebarOpen}
        loading={conversationsLoading}
        onToggle={() => setSidebarCollapsed((previous) => !previous)}
        onClose={() => setMobileSidebarOpen(false)}
        onNewChat={handleNewChat}
        onSelectConversation={selectConversation}
      />

      <div className="flex min-h-0 min-w-0 flex-1 flex-col overflow-hidden">
        <Topbar
          title={title}
          backendOnline={backendOnline}
          onMenuClick={() => setMobileSidebarOpen(true)}
        />

        <ChatLayout
          messages={messages}
          loading={messagesLoading}
          sending={sending}
          error={error}
          onSend={handleSend}
          onDismissError={() => setError(null)}
        />
      </div>
    </div>
  );
}
