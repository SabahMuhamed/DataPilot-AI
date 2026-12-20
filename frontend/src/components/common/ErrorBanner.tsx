
import { AlertCircle, X } from "lucide-react";

type ErrorBannerProps = {
  message: string;
  onClose?: () => void;
};

export default function ErrorBanner({
  message,
  onClose,
}: ErrorBannerProps) {
  return (
    <div className="flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
      <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />

      <p className="min-w-0 flex-1">{message}</p>

      {onClose && (
        <button
          type="button"
          onClick={onClose}
          className="rounded-md p-1 hover:bg-red-100"
          aria-label="Dismiss error"
        >
          <X className="h-4 w-4" />
        </button>
      )}
    </div>
  );
}
