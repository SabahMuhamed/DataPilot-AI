import {
  Bot,
  MessageSquare,
  Plus,
  PanelLeftClose,
  PanelLeftOpen,
  X,
} from "lucide-react";
import type { Conversation } from "../../types";

type SidebarProps = {
  conversations: Conversation[];
  activeConversationId: number | null;
  collapsed: boolean;
  mobileOpen: boolean;
  loading?: boolean;
  onToggle: () => void;
  onClose: () => void;
  onNewChat: () => void;
  onSelectConversation: (id: number) => void;
};

export default function Sidebar({
  conversations,
  activeConversationId,
  collapsed,
  mobileOpen,
  loading = false,
  onToggle,
  onClose,
  onNewChat,
  onSelectConversation,
}: SidebarProps) {
  const handleNewChat = () => {
    onNewChat();
    onClose();
  };

  const handleSelect = (id: number) => {
    onSelectConversation(id);
    onClose();
  };

  return (
    <>
      {mobileOpen && (
        <button
          type="button"
          aria-label="Close sidebar"
          onClick={onClose}
          className="fixed inset-0 z-40 bg-black/40 backdrop-blur-[1px] lg:hidden"
        />
      )}

      <aside
        className={`
          fixed inset-y-0 left-0 z-50 flex h-full flex-col
          border-r border-slate-200 bg-[#f9f9f9] text-slate-800
          shadow-xl transition-all duration-200
          lg:relative lg:z-20 lg:shadow-none
          ${collapsed ? "lg:w-16" : "lg:w-65"}
          w-[min(86vw,280px)]
          ${mobileOpen ? "translate-x-0" : "-translate-x-full"}
          lg:translate-x-0
        `}
      >
        {/* Header */}
        <div
          className={`flex h-14 shrink-0 items-center ${
            collapsed ? "justify-center px-2" : "justify-between px-4"
          }`}
        >
          <div className="flex min-w-0 items-center gap-2.5">
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-slate-900 text-white">
              <Bot size={19} />
            </div>

            {!collapsed && (
              <span className="truncate text-sm font-semibold tracking-tight">
                DataPilot
              </span>
            )}
          </div>

          {/* Desktop collapse button */}
          <button
            type="button"
            onClick={onToggle}
            aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
            title={collapsed ? "Expand sidebar" : "Collapse sidebar"}
            className="hidden h-9 w-9 shrink-0 items-center justify-center rounded-lg text-slate-500 transition hover:bg-slate-200 hover:text-slate-900 lg:flex"
          >
            {collapsed ? (
              <PanelLeftOpen size={19} />
            ) : (
              <PanelLeftClose size={19} />
            )}
          </button>

          {/* Mobile close button */}
          <button
            type="button"
            onClick={onClose}
            aria-label="Close sidebar"
            className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg text-slate-500 hover:bg-slate-200 lg:hidden"
          >
            <X size={19} />
          </button>
        </div>

        {/* New chat */}
        <div className={`shrink-0 ${collapsed ? "px-2" : "px-3"}`}>
          <button
            type="button"
            onClick={handleNewChat}
            title="New chat"
            className={`flex min-h-10 w-full items-center rounded-lg text-sm font-medium text-slate-700 transition hover:bg-slate-200/70 ${
              collapsed ? "justify-center px-0" : "gap-3 px-3"
            }`}
          >
            <Plus size={19} className="shrink-0" />
            {!collapsed && <span>New chat</span>}
          </button>
        </div>

        {/* Conversation history */}
        {!collapsed && (
          <div className="min-h-0 flex-1 overflow-y-auto px-3 pb-4 pt-7">
            <p className="mb-2 px-2 text-[11px] font-semibold text-slate-500">
              Your chats
            </p>

            {loading ? (
              <p className="px-2 py-3 text-xs text-slate-400">
                Loading chats...
              </p>
            ) : conversations.length === 0 ? (
              <p className="px-2 py-3 text-xs text-slate-400">
                Your conversations will appear here.
              </p>
            ) : (
              <div className="space-y-1">
                {conversations.map((conversation) => {
                  const active =
                    activeConversationId === conversation.id;

                  return (
                    <button
                      key={conversation.id}
                      type="button"
                      onClick={() => handleSelect(conversation.id)}
                      title={conversation.title || "New conversation"}
                      className={`flex min-h-10 w-full items-center gap-2.5 rounded-lg px-2.5 py-2 text-left text-[13px] transition ${
                        active
                          ? "bg-slate-200/80 text-slate-900"
                          : "text-slate-600 hover:bg-slate-200/60 hover:text-slate-900"
                      }`}
                    >
                      <MessageSquare
                        size={15}
                        className="shrink-0 text-slate-500"
                      />
                      <span className="min-w-0 flex-1 truncate">
                        {conversation.title || "New conversation"}
                      </span>
                    </button>
                  );
                })}
              </div>
            )}
          </div>
        )}

        {collapsed && <div className="flex-1" />}

        {/* Workspace */}
        <div
          className={`shrink-0 border-t border-slate-200 py-3 ${
            collapsed ? "flex justify-center px-2" : "px-3"
          }`}
        >
          <div
            title="DataPilot Workspace"
            className={`flex min-w-0 items-center rounded-lg p-2 ${
              collapsed ? "justify-center" : "gap-2.5"
            }`}
          >
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-slate-800 text-xs font-semibold text-white">
              DP
            </div>

            {!collapsed && (
              <div className="min-w-0">
                <p className="truncate text-xs font-semibold text-slate-800">
                  DataPilot Workspace
                </p>
                <p className="truncate text-[10px] text-slate-500">
                  AI Analytics Assistant
                </p>
              </div>
            )}
          </div>
        </div>
      </aside>
    </>
  );
}