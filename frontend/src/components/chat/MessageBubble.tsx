
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Bot, User } from "lucide-react";
import type { ChatEntry } from "../../hooks/useChat";
import VisualizationSection from "../visualizations/VisualizationSection";

type MessageBubbleProps = {
  message: ChatEntry;
};

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === "user";

  return (
    <div className={`flex min-w-0 gap-3 ${isUser ? "flex-row-reverse" : ""}`}>
      <div
        className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-xl ${
          isUser
            ? "bg-slate-200 text-slate-700"
            : "bg-indigo-600 text-white"
        }`}
      >
        {isUser ? <User size={17} /> : <Bot size={18} />}
      </div>

      <div className={`min-w-0 flex-1 ${isUser ? "flex justify-end" : ""}`}>
        <div
          className={`min-w-0 max-w-full rounded-2xl px-4 py-3 sm:max-w-[95%] ${
            isUser
              ? "w-fit rounded-tr-sm bg-indigo-600 text-white"
              : "w-full rounded-tl-sm border border-slate-200 bg-white text-slate-800 shadow-sm"
          }`}
        >
          <div
            className={`prose prose-sm max-w-none wrap-break-word ${
              isUser ? "prose-invert" : "prose-slate"
            }`}
          >
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {message.content}
            </ReactMarkdown>
          </div>

          <div
            className={`mt-2 text-[10px] ${
              isUser ? "text-indigo-200" : "text-slate-400"
            }`}
          >
            {new Date(message.created_at).toLocaleTimeString("en-IN", {
              hour: "2-digit",
              minute: "2-digit",
            })}
          </div>

          {!isUser && message.visualizations && (
            <VisualizationSection
              visualizations={message.visualizations}
            />
          )}
        </div>
      </div>
    </div>
  );
}
