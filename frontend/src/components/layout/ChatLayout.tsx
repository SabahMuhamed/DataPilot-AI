import MessageList from "../chat/MessageList";
import WelcomeScreen from "../chat/WelcomeScreen";
import ChatInput from "../chat/ChatInput";
import ErrorBanner from "../common/ErrorBanner";
import type { ChatEntry } from "../../hooks/useChat";

type ChatLayoutProps = {
  messages: ChatEntry[];
  loading: boolean;
  sending: boolean;
  error: string | null;
  onSend: (message: string) => void;
  onDismissError: () => void;
};

export default function ChatLayout({
  messages,
  loading,
  sending,
  error,
  onSend,
  onDismissError,
}: ChatLayoutProps) {
  const hasMessages = messages.length > 0;

  return (
    <main className="flex min-h-0 min-w-0 flex-1 flex-col overflow-hidden bg-white">
      <div className="flex min-h-0 min-w-0 flex-1 flex-col overflow-hidden">
        {!hasMessages && !loading ? (
          <WelcomeScreen onSuggestionClick={onSend} />
        ) : (
          <MessageList
            messages={messages}
            loading={loading}
            sending={sending}
          />
        )}
      </div>

      {error && (
        <div className="z-10 shrink-0 px-3 pb-2 sm:px-6">
          <div className="mx-auto w-full max-w-4xl">
            <ErrorBanner
              message={error}
              onClose={onDismissError}
            />
          </div>
        </div>
      )}

      <div className="z-10 shrink-0 bg-white pb-[env(safe-area-inset-bottom)]">
        <ChatInput
          onSend={onSend}
          sending={sending}
          disabled={loading}
        />
      </div>
    </main>
  );
}