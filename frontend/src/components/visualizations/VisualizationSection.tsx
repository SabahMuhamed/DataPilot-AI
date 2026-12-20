
import type { Visualizations } from "../../types";
import KPICards from "./KPICards";
import ChartCard from "./ChartCard";
import DataTable from "./DataTable";
import AttentionPanel from "./AttentionPanel";

type VisualizationSectionProps = {
  visualizations?: Visualizations;
};

export default function VisualizationSection({
  visualizations,
}: VisualizationSectionProps) {
  if (!visualizations) return null;

  const hasContent =
    (visualizations.kpis?.length ?? 0) > 0 ||
    (visualizations.charts?.length ?? 0) > 0 ||
    (visualizations.tables?.length ?? 0) > 0 ||
    (visualizations.attention?.length ?? 0) > 0;

  if (!hasContent) return null;

  return (
    <div className="mt-5 flex w-full min-w-0 flex-col gap-5">
      {/* KPI cards */}
      {visualizations.kpis?.length ? (
        <div className="w-full min-w-0">
          <KPICards items={visualizations.kpis} />
        </div>
      ) : null}

      {/* Charts */}
      {visualizations.charts?.length ? (
        <div className="grid w-full min-w-0 grid-cols-1 gap-3 sm:gap-4 xl:grid-cols-2">
          {visualizations.charts.map((chart, index) => (
            <div
              key={`${chart.title}-${index}`}
              className="w-full min-w-0"
            >
              <ChartCard chart={chart} />
            </div>
          ))}
        </div>
      ) : null}

      {/* Data tables */}
      {visualizations.tables?.length ? (
        <div className="flex w-full min-w-0 flex-col gap-4">
          {visualizations.tables.map((table, index) => (
            <div
              key={`${table.title}-${index}`}
              className="w-full min-w-0"
            >
              <DataTable table={table} />
            </div>
          ))}
        </div>
      ) : null}

      {/* Attention items */}
      {visualizations.attention?.length ? (
        <div className="w-full min-w-0">
          <AttentionPanel items={visualizations.attention} />
        </div>
      ) : null}
    </div>
  );
}
