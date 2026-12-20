
import { Inbox } from "lucide-react";

type EmptyStateProps = {
  title: string;
  description?: string;
};

export default function EmptyState({
  title,
  description,
}: EmptyStateProps) {
  return (
    <div className="flex min-h-40 flex-col items-center justify-center px-4 py-8 text-center">
      <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-2xl bg-slate-100 text-slate-400">
        <Inbox size={22} />
      </div>

      <h3 className="text-sm font-semibold text-slate-700">{title}</h3>

      {description && (
        <p className="mt-1 max-w-sm text-xs leading-5 text-slate-500">
          {description}
        </p>
      )}
    </div>
  );
}
