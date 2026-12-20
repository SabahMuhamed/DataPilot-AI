
import { useEffect, useRef } from "react";
import type { ChatEntry } from "../../hooks/useChat";
import MessageBubble from "./MessageBubble";
import TypingIndicator from "./TypingIndicator";
import LoadingSpinner from "../common/LoadingSpinner";

type MessageListProps = {
  messages: ChatEntry[];
  loading: boolean;
  sending: boolean;
};

export default function MessageList({
  messages,
  loading,
  sending,
}: MessageListProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
      block: "end",
    });
  }, [messages, sending]);

  if (loading) {
    return (
      <div className="flex flex-1 items-center justify-center">
        <LoadingSpinner label="Loading conversation..." />
      </div>
    );
  }

  return (
    <div className="flex-1 overflow-y-auto">
      <div className="mx-auto flex w-full max-w-5xl flex-col gap-6 px-4 py-6 sm:px-6">
        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}

        {sending && <TypingIndicator />}

        <div ref={bottomRef} />
      </div>
    </div>
  );
}
