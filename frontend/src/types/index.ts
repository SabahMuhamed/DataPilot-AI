
export type Conversation = {
  id: number;
  title: string;
  created_at: string;
  updated_at: string;
};


export type ChatMessage = {
  id: number;
  role: "user" | "assistant";
  content: string;
  created_at: string;
  visualizations?: Visualizations | null;
};


export type TokenUsage = {
  api_requests: number;
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
  thoughts_tokens: number;
  cached_tokens: number;
  tool_calls: number;
};

export type ToolCall = {
  name: string;
  arguments: Record<string, unknown>;
  success: boolean;
};

export type KPI = {
  label: string;
  value: number;
  format: "currency" | "number";
};

export type ChartSeries = {
  key: string;
  label: string;
  format: "currency" | "number";
};

export type ChartData = Record<string, string | number>;

export type VisualizationChart = {
  type: "bar" | "line";
  title: string;
  description: string;
  data: ChartData[];
  x_key: string;
  series: ChartSeries[];
};

export type AttentionItem = {
  severity: "critical" | "high" | "medium" | "low";
  title: string;
  description: string;
  source?: string;
};

export type DataTableColumn = {
  key: string;
  label: string;
  format: "text" | "number" | "currency";
};

export type DataTable = {
  title: string;
  description: string;
  columns: DataTableColumn[];
  rows: Record<string, string | number>[];
};

export type Visualizations = {
  kpis: KPI[];
  charts: VisualizationChart[];
  attention: AttentionItem[];
  tables?: DataTable[];
};

export type ChatResponse = {
  conversation_id: number;
  answer: string;
  tool_calls: ToolCall[];
  token_usage: TokenUsage;
  visualizations?: Visualizations;
};
