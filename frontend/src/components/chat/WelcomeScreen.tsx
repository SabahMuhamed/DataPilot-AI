import {
  BarChart3,
  Package,
  TrendingUp,
  Users,
  Sparkles,
  ArrowUpRight,
} from "lucide-react";

type WelcomeScreenProps = {
  onSuggestionClick: (question: string) => void;
};

const suggestions = [
  {
    title: "Sales overview",
    description: "Analyze total revenue, profit and sales trends.",
    question: "Give me a complete sales overview.",
    icon: TrendingUp,
    color: "bg-emerald-50 text-emerald-600",
  },
  {
    title: "Top products",
    description: "Find the best-performing products.",
    question: "Show me the top 5 products by revenue.",
    icon: Package,
    color: "bg-blue-50 text-blue-600",
  },
  {
    title: "Outlet performance",
    description: "Compare performance across outlets.",
    question: "Compare all outlets by revenue and profit.",
    icon: BarChart3,
    color: "bg-violet-50 text-violet-600",
  },
  {
    title: "Inventory insights",
    description: "Identify low-stock products that need attention.",
    question: "Show me all low stock products.",
    icon: Users,
    color: "bg-amber-50 text-amber-600",
  },
];

export default function WelcomeScreen({
  onSuggestionClick,
}: WelcomeScreenProps) {
  return (
    <div className="flex min-h-full flex-1 items-center justify-center overflow-y-auto px-4 py-7 sm:px-6 sm:py-10">
      <div className="mx-auto w-full max-w-3xl">
        <div className="mx-auto mb-7 flex max-w-xl flex-col items-center text-center sm:mb-9">
          <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-2xl bg-slate-900 text-white sm:mb-5 sm:h-16 sm:w-16">
            <Sparkles size={25} />
          </div>

          <h1 className="text-[25px] font-bold leading-tight tracking-tight text-slate-900 sm:text-3xl md:text-4xl">
            Welcome to DataPilot AI
          </h1>

          <p className="mt-3 max-w-md text-[13px] leading-6 text-slate-500 sm:text-base">
            Your intelligent business analytics assistant. Ask questions
            about your data and get actionable insights, charts and reports.
          </p>
        </div>

        <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2 sm:gap-4">
          {suggestions.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.title}
                type="button"
                onClick={() => onSuggestionClick(item.question)}
                className="group flex min-h-22 min-w-0 items-center gap-3 rounded-xl border border-slate-200 bg-white p-3.5 text-left transition hover:border-slate-300 hover:bg-slate-50 active:scale-[0.99] sm:min-h-28 sm:items-start sm:gap-4 sm:rounded-2xl sm:p-5"
              >
                <div
                  className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-xl sm:h-11 sm:w-11 ${item.color}`}
                >
                  <Icon size={20} />
                </div>

                <div className="min-w-0 flex-1">
                  <div className="flex items-center justify-between gap-2">
                    <h3 className="text-sm font-semibold text-slate-800 sm:text-base">
                      {item.title}
                    </h3>
                    <ArrowUpRight
                      size={16}
                      className="shrink-0 text-slate-300 transition group-hover:text-slate-700"
                    />
                  </div>

                  <p className="mt-1 text-xs leading-5 text-slate-500 sm:text-sm">
                    {item.description}
                  </p>
                </div>
              </button>
            );
          })}
        </div>

        <p className="mt-6 text-center text-[11px] text-slate-400 sm:mt-7 sm:text-xs">
          Start with a suggested question or type your own below.
        </p>
      </div>
    </div>
  );
}