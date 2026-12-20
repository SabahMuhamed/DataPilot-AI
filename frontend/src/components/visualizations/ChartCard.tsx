import {
  ResponsiveContainer,
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from "recharts";
import type { VisualizationChart } from "../../types";
import { formatCurrency, formatNumber } from "../../utils/formatters";

type ChartCardProps = {
  chart: VisualizationChart;
};

const chartColors = [
  "#6366f1",
  "#0d9488",
  "#f59e0b",
  "#ec4899",
  "#8b5cf6",
];

function formatAxisValue(value: number, format: string) {
  if (format === "currency") {
    const absolute = Math.abs(value);

    if (absolute >= 10000000) return `₹${(value / 10000000).toFixed(1)}Cr`;
    if (absolute >= 100000) return `₹${(value / 100000).toFixed(1)}L`;
    if (absolute >= 1000) return `₹${(value / 1000).toFixed(0)}K`;

    return `₹${formatNumber(value)}`;
  }

  return formatNumber(value);
}

export default function ChartCard({ chart }: ChartCardProps) {
  if (!chart.data?.length || !chart.series?.length) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-4 sm:rounded-2xl sm:p-5">
        <h3 className="font-semibold text-slate-800">{chart.title}</h3>
        <p className="mt-3 text-sm text-slate-500">No chart data available.</p>
      </div>
    );
  }

  const isLine = chart.type === "line";

  const commonXAxis = (
    <XAxis
      dataKey={chart.x_key}
      tick={{ fontSize: 10, fill: "#64748b" }}
      tickLine={false}
      axisLine={false}
      interval="preserveStartEnd"
      minTickGap={22}
      tickMargin={8}
    />
  );

  const commonYAxis = (
    <YAxis
      tick={{ fontSize: 9, fill: "#64748b" }}
      tickLine={false}
      axisLine={false}
      width={48}
      tickFormatter={(value) =>
        formatAxisValue(
          Number(value),
          chart.series[0]?.format ?? "number",
        )
      }
    />
  );

  const commonTooltip = (
    <Tooltip
      formatter={(value, name) => {
        const series = chart.series.find((item) => item.key === name);
        const number = Number(value ?? 0);

        return [
          series?.format === "currency"
            ? formatCurrency(number)
            : formatNumber(number),
          series?.label ?? String(name),
        ];
      }}
      contentStyle={{
        borderRadius: 10,
        border: "1px solid #e2e8f0",
        fontSize: 11,
        maxWidth: "220px",
      }}
    />
  );

  return (
    <section className="min-w-0 overflow-hidden rounded-xl border border-slate-200 bg-white p-3 shadow-sm sm:rounded-2xl sm:p-5">
      <div className="mb-3 sm:mb-4">
        <h3 className="wrap-break-word text-sm font-semibold text-slate-900 sm:text-base">
          {chart.title}
        </h3>

        {chart.description && (
          <p className="mt-1 text-xs leading-5 text-slate-500 sm:text-sm">
            {chart.description}
          </p>
        )}
      </div>

      <div className="h-52 w-full min-w-0 sm:h-72">
        <ResponsiveContainer width="100%" height="100%">
          {isLine ? (
            <LineChart
              data={chart.data}
              margin={{ top: 8, right: 5, left: -10, bottom: 4 }}
            >
              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
                stroke="#e2e8f0"
              />
              {commonXAxis}
              {commonYAxis}
              {commonTooltip}

              {chart.series.length > 1 && (
                <Legend
                  wrapperStyle={{ fontSize: 10, paddingTop: 8 }}
                />
              )}

              {chart.series.map((series, index) => (
                <Line
                  key={series.key}
                  type="monotone"
                  dataKey={series.key}
                  name={series.label}
                  stroke={chartColors[index % chartColors.length]}
                  strokeWidth={2.5}
                  dot={{ r: 2.5 }}
                  activeDot={{ r: 5 }}
                />
              ))}
            </LineChart>
          ) : (
            <BarChart
              data={chart.data}
              margin={{ top: 8, right: 5, left: -10, bottom: 4 }}
            >
              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
                stroke="#e2e8f0"
              />
              {commonXAxis}
              {commonYAxis}
              {commonTooltip}

              {chart.series.length > 1 && (
                <Legend
                  wrapperStyle={{ fontSize: 10, paddingTop: 8 }}
                />
              )}

              {chart.series.map((series, index) => (
                <Bar
                  key={series.key}
                  dataKey={series.key}
                  name={series.label}
                  fill={chartColors[index % chartColors.length]}
                  radius={[4, 4, 0, 0]}
                  maxBarSize={42}
                />
              ))}
            </BarChart>
          )}
        </ResponsiveContainer>
      </div>

      {chart.series.length > 1 && (
        <div className="mt-2 flex flex-wrap gap-x-3 gap-y-2">
          {chart.series.map((series, index) => (
            <div key={series.key} className="flex items-center gap-1.5">
              <span
                className="h-2 w-2 shrink-0 rounded-sm"
                style={{
                  backgroundColor: chartColors[index % chartColors.length],
                }}
              />
              <span className="text-[10px] text-slate-500 sm:text-xs">
                {series.label}
              </span>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}