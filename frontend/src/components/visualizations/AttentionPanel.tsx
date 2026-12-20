
import {
  AlertCircle,
  AlertTriangle,
  Info,
  ShieldAlert,
} from "lucide-react";

import type { AttentionItem } from "../../types";

type AttentionPanelProps = {
  items: AttentionItem[];
};

const severityConfig = {
  critical: {
    label: "Critical",
    icon: ShieldAlert,
    styles: "bg-red-50 text-red-700 border-red-200",
    iconColor: "text-red-600",
  },
  high: {
    label: "High",
    icon: AlertCircle,
    styles: "bg-orange-50 text-orange-700 border-orange-200",
    iconColor: "text-orange-600",
  },
  medium: {
    label: "Medium",
    icon: AlertTriangle,
    styles: "bg-amber-50 text-amber-700 border-amber-200",
    iconColor: "text-amber-600",
  },
  low: {
    label: "Low",
    icon: Info,
    styles: "bg-blue-50 text-blue-700 border-blue-200",
    iconColor: "text-blue-600",
  },
};

const fallbackConfig = {
  label: "Info",
  icon: Info,
  styles: "bg-slate-50 text-slate-700 border-slate-200",
  iconColor: "text-slate-500",
};

export default function AttentionPanel({ items }: AttentionPanelProps) {
  if (!items?.length) return null;

  return (
    <section className="w-full min-w-0 rounded-2xl border border-slate-200 bg-white p-3 shadow-sm sm:p-5">
      {/* Header */}
      <div className="mb-4 flex min-w-0 flex-wrap items-center justify-between gap-2">
        <div className="min-w-0">
          <h3 className="text-sm font-semibold text-slate-900 sm:text-base">
            Requires attention
          </h3>

          <p className="mt-1 text-xs text-slate-500">
            Business items that may need action.
          </p>
        </div>

        <span className="shrink-0 rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-600">
          {items.length} {items.length === 1 ? "alert" : "alerts"}
        </span>
      </div>

      {/* Alerts */}
      <div className="flex min-w-0 flex-col gap-3">
        {items.map((item, index) => {
          const config =
            severityConfig[
              item.severity as keyof typeof severityConfig
            ] ?? fallbackConfig;

          const Icon = config.icon;

          return (
            <div
              key={`${item.title}-${index}`}
              className="flex min-w-0 items-start gap-2.5 rounded-xl border border-slate-100 p-3 sm:gap-3"
            >
              <div className={`mt-0.5 shrink-0 ${config.iconColor}`}>
                <Icon size={18} />
              </div>

              <div className="min-w-0 flex-1">
                <div className="flex min-w-0 flex-wrap items-center gap-2">
                  <h4 className="min-w-0 wrap-break-word text-sm font-medium text-slate-800">
                    {item.title}
                  </h4>

                  <span
                    className={`shrink-0 rounded-full border px-2 py-0.5 text-[10px] font-semibold ${config.styles}`}
                  >
                    {config.label}
                  </span>
                </div>

                <p className="mt-1 wrap-break-word text-xs leading-5 text-slate-500 sm:text-sm">
                  {item.description}
                </p>

                {item.source && (
                  <p className="mt-2 break-all text-[10px] leading-4 text-slate-400">
                    Source: {item.source}
                  </p>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
}
