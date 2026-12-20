import type { DataTable as DataTableType } from "../../types";
import {
  formatCurrency,
  formatNumber,
  formatLabel,
} from "../../utils/formatters";

type DataTableProps = {
  table: DataTableType;
};

function formatCell(value: string | number, format: string) {
  if (typeof value !== "number") return String(value);

  if (format === "currency") return formatCurrency(value);
  if (format === "number") return formatNumber(value);

  return String(value);
}

export default function DataTable({ table }: DataTableProps) {
  if (!table.columns?.length) return null;

  return (
    <section className="w-full min-w-0 overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm sm:rounded-2xl">
      <div className="border-b border-slate-100 px-3 py-3.5 sm:px-5 sm:py-4">
        <h3 className="wrap-break-word text-sm font-semibold text-slate-900 sm:text-base">
          {table.title}
        </h3>

        {table.description && (
          <p className="mt-1 text-xs leading-5 text-slate-500 sm:text-sm">
            {table.description}
          </p>
        )}
      </div>

      {table.rows.length === 0 ? (
        <p className="p-4 text-sm text-slate-500">No records found.</p>
      ) : (
        <div className="w-full min-w-0 overflow-x-auto overscroll-x-contain">
          <table className="w-full min-w-130 border-collapse text-left text-xs sm:text-sm">
            <thead className="bg-slate-50">
              <tr>
                {table.columns.map((column) => (
                  <th
                    key={column.key}
                    className="whitespace-nowrap px-3 py-3 font-semibold text-slate-600 sm:px-4"
                  >
                    {column.label || formatLabel(column.key)}
                  </th>
                ))}
              </tr>
            </thead>

            <tbody className="divide-y divide-slate-100">
              {table.rows.map((row, rowIndex) => (
                <tr
                  key={rowIndex}
                  className="transition hover:bg-slate-50"
                >
                  {table.columns.map((column) => (
                    <td
                      key={column.key}
                      className="whitespace-nowrap px-3 py-3 text-slate-700 sm:px-4"
                    >
                      {formatCell(row[column.key] ?? "", column.format)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <div className="flex items-center justify-between gap-2 border-t border-slate-100 px-3 py-3 sm:px-4">
        <span className="text-[11px] text-slate-400">
          {table.rows.length}{" "}
          {table.rows.length === 1 ? "record" : "records"}
        </span>

        {table.rows.length > 0 && (
          <span className="text-[10px] text-slate-400 sm:hidden">
            Swipe table →
          </span>
        )}
      </div>
    </section>
  );
}