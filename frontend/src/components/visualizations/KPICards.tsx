
import {
  Activity,
  DollarSign,
  ShoppingCart,
  Package,
  TrendingUp,
} from "lucide-react";

import type { KPI } from "../../types";
import { formatCurrency, formatNumber } from "../../utils/formatters";

type KPICardsProps = {
  items: KPI[];
};

const icons = [
  DollarSign,
  TrendingUp,
  ShoppingCart,
  Package,
  Activity,
];

export default function KPICards({ items }: KPICardsProps) {
  if (!items?.length) return null;

  return (
    <div className="grid w-full min-w-0 grid-cols-1 gap-3 min-[360px]:grid-cols-2 xl:grid-cols-4 sm:gap-4">
      {items.map((item, index) => {
        const Icon = icons[index % icons.length];

        const formattedValue =
          item.format === "currency"
            ? formatCurrency(item.value)
            : formatNumber(item.value);

        return (
          <div
            key={`${item.label}-${index}`}
            className="min-w-0 rounded-2xl border border-slate-200 bg-white p-3 shadow-sm sm:p-5"
          >
            <div className="flex min-w-0 items-center justify-between gap-2">
              <p className="min-w-0 wrap-break-word text-xs font-medium leading-5 text-slate-500 sm:text-sm">
                {item.label}
              </p>

              <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600 sm:h-9 sm:w-9">
                <Icon size={17} />
              </div>
            </div>

            <p className="mt-3 min-w-0 wrap-break-word text-xl font-bold tracking-tight text-slate-900 sm:text-2xl">
              {formattedValue}
            </p>
          </div>
        );
      })}
    </div>
  );
}
