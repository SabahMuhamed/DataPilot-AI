import { Menu, Wifi, WifiOff } from "lucide-react";

type TopbarProps = {
  title: string;
  backendOnline: boolean;
  onMenuClick: () => void;
};

export default function Topbar({
  title,
  backendOnline,
  onMenuClick,
}: TopbarProps) {
  return (
    <header className="flex h-14 min-h-14 shrink-0 items-center justify-between gap-2 border-b border-slate-200 bg-white px-3 sm:px-5">
      <div className="flex min-w-0 items-center gap-2.5">
        <button
          type="button"
          onClick={onMenuClick}
          aria-label="Open navigation"
          className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg text-slate-600 transition hover:bg-slate-100 lg:hidden"
        >
          <Menu size={21} />
        </button>

        <div className="min-w-0">
          <h2 className="truncate text-sm font-semibold text-slate-800">
            {title}
          </h2>
          <p className="hidden truncate text-[11px] text-slate-400 sm:block">
            Business Intelligence Assistant
          </p>
        </div>
      </div>

      <div
        className={`flex shrink-0 items-center gap-1.5 rounded-full px-2 py-1.5 text-[10px] font-medium sm:px-3 sm:text-xs ${
          backendOnline
            ? "bg-emerald-50 text-emerald-700"
            : "bg-red-50 text-red-700"
        }`}
      >
        {backendOnline ? <Wifi size={13} /> : <WifiOff size={13} />}
        <span className="hidden min-[380px]:inline">
          {backendOnline ? "Backend connected" : "Backend offline"}
        </span>
        <span className="min-[380px]:hidden">
          {backendOnline ? "Online" : "Offline"}
        </span>
      </div>
    </header>
  );
}