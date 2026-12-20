
import re
from typing import Any


# ---------------------------------------------------------
# COMMON HELPERS
# ---------------------------------------------------------

def safe_number(value):
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def unwrap_tool_data(data):
    if isinstance(data, dict) and "results" in data:
        return data["results"]

    return data


def get_value(item, *keys, default=0):
    """Return the first available non-None field."""
    for key in keys:
        if key in item and item[key] is not None:
            return item[key]

    return default


def get_total_cost(item):
    """
    Use an explicit cost field when available.
    Otherwise calculate revenue minus gross profit.
    """
    cost = get_value(
        item,
        "total_cost",
        "cost",
        "total_cost_amount",
        default=None,
    )

    if cost is not None:
        return safe_number(cost)

    revenue = safe_number(item.get("revenue"))
    profit = safe_number(item.get("gross_profit"))

    return revenue - profit


def short_outlet_name(name):
    """Shorten outlet names for chart axis labels only."""
    name = str(name or "Unknown")

    replacements = {
        " Branch": "",
        " Main": "",
        " Store": "",
        " Central": "",
    }

    for old, new in replacements.items():
        name = name.replace(old, new)

    return name


# ---------------------------------------------------------
# VISUALIZATION INTENT DETECTION
# ---------------------------------------------------------

def detect_visualization_intent(question: str) -> dict[str, bool]:
    """
    Decide which visual components the user actually requested.

    Rules:
    - Chart/graph/trend requests generate charts.
    - Comparison requests generate charts and tables.
    - Explicit table requests generate tables.
    - KPI requests generate KPI cards.
    - Dashboard/overview requests generate all visual sections.

    Ordinary factual questions do not automatically generate
    charts, tables, or KPI cards.
    """

    question = (question or "").strip().lower()

    if not question:
        return {
            "charts": False,
            "tables": False,
            "kpis": False,
        }

    chart_pattern = re.compile(
        r"\b("
        r"chart|charts|graph|graphs|plot|plots|"
        r"visuali[sz]e|visuali[sz]ation|"
        r"trend|trends|over time|"
        r"line chart|bar chart|pie chart|"
        r"monthly sales|monthly revenue"
        r")\b",
        re.IGNORECASE,
    )

    table_pattern = re.compile(
        r"\b("
        r"table|tables|tabular|"
        r"show as table|"
        r"in table format"
        r")\b",
        re.IGNORECASE,
    )

    comparison_pattern = re.compile(
        r"\b("
        r"compare|comparison|comparative|"
        r"versus|vs\.?|"
        r"performance comparison"
        r")\b",
        re.IGNORECASE,
    )

    dashboard_pattern = re.compile(
        r"\b("
        r"dashboard|overview|"
        r"visual report|"
        r"complete report"
        r")\b",
        re.IGNORECASE,
    )

    kpi_pattern = re.compile(
        r"\b("
        r"kpi|kpis|"
        r"key metrics|"
        r"metric cards"
        r")\b",
        re.IGNORECASE,
    )

    is_dashboard = bool(dashboard_pattern.search(question))
    is_comparison = bool(comparison_pattern.search(question))

    charts_requested = (
        is_dashboard
        or is_comparison
        or bool(chart_pattern.search(question))
    )

    tables_requested = (
        is_dashboard
        or is_comparison
        or bool(table_pattern.search(question))
    )

    kpis_requested = (
        is_dashboard
        or bool(kpi_pattern.search(question))
    )

    return {
        "charts": charts_requested,
        "tables": tables_requested,
        "kpis": kpis_requested,
    }


# ---------------------------------------------------------
# KPI CARDS
# ---------------------------------------------------------

def build_kpis(tool_results: list[dict]) -> list[dict]:

    kpis = []

    for record in tool_results:

        if record.get("tool_name") != "get_sales_summary":
            continue

        data = unwrap_tool_data(record.get("data"))

        if not isinstance(data, dict):
            continue

        metrics = [
            ("Revenue", data.get("total_revenue"), "currency"),
            ("Gross profit", data.get("gross_profit"), "currency"),
            ("Orders", data.get("total_orders"), "number"),
            ("Units sold", data.get("units_sold"), "number"),
        ]

        for label, value, value_type in metrics:
            if value is None:
                continue

            kpis.append({
                "label": label,
                "value": safe_number(value),
                "format": value_type,
            })

    return kpis


# ---------------------------------------------------------
# TABLE BUILDERS
# ---------------------------------------------------------

def build_table(title, description, columns, rows):
    if not rows:
        return None

    return {
        "title": title,
        "description": description,
        "columns": columns,
        "rows": rows,
    }


def build_comparison_tables(tool_results: list[dict]) -> list[dict]:

    tables = []

    for record in tool_results:

        name = record.get("tool_name")
        data = unwrap_tool_data(record.get("data"))

        if not isinstance(data, list) or not data:
            continue

        # -------------------------------------------------
        # OUTLET COMPARISON
        # -------------------------------------------------

        if name == "get_outlet_analytics":

            rows = []

            for item in data:
                if not isinstance(item, dict):
                    continue

                rows.append({
                    "outlet": get_value(
                        item,
                        "outlet",
                        "outlet_name",
                        default="Unknown",
                    ),
                    "city": get_value(item, "city", default="—"),
                    "orders": safe_number(
                        get_value(item, "orders", "total_orders")
                    ),
                    "units_sold": safe_number(
                        get_value(item, "units_sold", "total_units")
                    ),
                    "revenue": safe_number(item.get("revenue")),
                    "total_cost": get_total_cost(item),
                    "gross_profit": safe_number(item.get("gross_profit")),
                })

            table = build_table(
                title="Outlet Performance Comparison",
                description=(
                    "Compare orders, units sold, revenue, total cost "
                    "and gross profit across outlets."
                ),
                columns=[
                    {"key": "outlet", "label": "Outlet", "format": "text"},
                    {"key": "city", "label": "City", "format": "text"},
                    {"key": "orders", "label": "Orders", "format": "number"},
                    {"key": "units_sold", "label": "Units Sold", "format": "number"},
                    {"key": "revenue", "label": "Revenue", "format": "currency"},
                    {"key": "total_cost", "label": "Total Cost*", "format": "currency"},
                    {"key": "gross_profit", "label": "Gross Profit", "format": "currency"},
                ],
                rows=rows,
            )

            if table:
                tables.append(table)

        # -------------------------------------------------
        # PRODUCT COMPARISON
        # -------------------------------------------------

        elif name == "get_top_products":

            rows = []

            for item in data:
                if not isinstance(item, dict):
                    continue

                rows.append({
                    "product": get_value(
                        item,
                        "product",
                        "product_name",
                        default="Unknown",
                    ),
                    "units_sold": safe_number(
                        get_value(item, "units_sold", "quantity")
                    ),
                    "revenue": safe_number(item.get("revenue")),
                    "total_cost": get_total_cost(item),
                    "gross_profit": safe_number(item.get("gross_profit")),
                })

            table = build_table(
                title="Product Performance Comparison",
                description="Compare product sales, revenue and profitability.",
                columns=[
                    {"key": "product", "label": "Product", "format": "text"},
                    {"key": "units_sold", "label": "Units Sold", "format": "number"},
                    {"key": "revenue", "label": "Revenue", "format": "currency"},
                    {"key": "total_cost", "label": "Total Cost*", "format": "currency"},
                    {"key": "gross_profit", "label": "Gross Profit", "format": "currency"},
                ],
                rows=rows,
            )

            if table:
                tables.append(table)

        # -------------------------------------------------
        # CATEGORY COMPARISON
        # -------------------------------------------------

        elif name == "get_category_analytics":

            rows = []

            for item in data:
                if not isinstance(item, dict):
                    continue

                rows.append({
                    "category": get_value(
                        item,
                        "category",
                        default="Unknown",
                    ),
                    "units_sold": safe_number(
                        get_value(item, "units_sold", "quantity")
                    ),
                    "revenue": safe_number(item.get("revenue")),
                    "gross_profit": safe_number(item.get("gross_profit")),
                })

            table = build_table(
                title="Category Performance Comparison",
                description="Compare revenue and gross profit by category.",
                columns=[
                    {"key": "category", "label": "Category", "format": "text"},
                    {"key": "units_sold", "label": "Units Sold", "format": "number"},
                    {"key": "revenue", "label": "Revenue", "format": "currency"},
                    {"key": "gross_profit", "label": "Gross Profit", "format": "currency"},
                ],
                rows=rows,
            )

            if table:
                tables.append(table)

        # -------------------------------------------------
        # EMPLOYEE COMPARISON
        # -------------------------------------------------

        elif name == "get_employee_sales":

            rows = []

            for item in data:
                if not isinstance(item, dict):
                    continue

                rows.append({
                    "employee": get_value(
                        item,
                        "employee",
                        "employee_name",
                        default="Unknown",
                    ),
                    "orders": safe_number(
                        get_value(item, "orders", "total_orders")
                    ),
                    "revenue": safe_number(item.get("revenue")),
                })

            table = build_table(
                title="Employee Performance Comparison",
                description="Compare employee sales and order performance.",
                columns=[
                    {"key": "employee", "label": "Employee", "format": "text"},
                    {"key": "orders", "label": "Orders", "format": "number"},
                    {"key": "revenue", "label": "Revenue", "format": "currency"},
                ],
                rows=rows,
            )

            if table:
                tables.append(table)

    return tables


# ---------------------------------------------------------
# CHART BUILDERS
# ---------------------------------------------------------

def build_bar_chart(title, description, data, x_key, series):

    if not data:
        return None

    return {
        "type": "bar",
        "title": title,
        "description": description,
        "data": data,
        "x_key": x_key,
        "series": series,
    }


def build_line_chart(title, description, data, x_key, series):

    if not data:
        return None

    return {
        "type": "line",
        "title": title,
        "description": description,
        "data": data,
        "x_key": x_key,
        "series": series,
    }


# ---------------------------------------------------------
# CHART GENERATION
# ---------------------------------------------------------

def build_visualizations(tool_results: list[dict]) -> list[dict]:

    charts = []

    for record in tool_results:

        name = record.get("tool_name")
        data = unwrap_tool_data(record.get("data"))

        # MONTHLY SALES

        if name == "get_monthly_sales" and isinstance(data, list):

            chart = build_line_chart(
                title="Monthly revenue trend",
                description="Revenue generated across the reporting period.",
                data=data,
                x_key="month",
                series=[
                    {
                        "key": "revenue",
                        "label": "Revenue",
                        "format": "currency",
                    }
                ],
            )

            if chart:
                charts.append(chart)

        # OUTLET PERFORMANCE

        elif name == "get_outlet_analytics" and isinstance(data, list):

            chart_data = [
                {
                    "name": short_outlet_name(
                        get_value(item, "outlet", "outlet_name", default="Unknown")
                    ),
                    "full_name": get_value(
                        item,
                        "outlet",
                        "outlet_name",
                        default="Unknown",
                    ),
                    "revenue": safe_number(item.get("revenue")),
                    "gross_profit": safe_number(item.get("gross_profit")),
                }
                for item in data
                if isinstance(item, dict)
            ]

            chart = build_bar_chart(
                title="Outlet performance",
                description="Compare revenue and gross profit across outlets.",
                data=chart_data,
                x_key="name",
                series=[
                    {
                        "key": "revenue",
                        "label": "Revenue",
                        "format": "currency",
                    },
                    {
                        "key": "gross_profit",
                        "label": "Gross profit",
                        "format": "currency",
                    },
                ],
            )

            if chart:
                charts.append(chart)

        # PRODUCT PERFORMANCE

        elif name == "get_top_products" and isinstance(data, list):

            chart_data = [
                {
                    "name": get_value(
                        item,
                        "product",
                        "product_name",
                        default="Unknown",
                    ),
                    "revenue": safe_number(item.get("revenue")),
                    "gross_profit": safe_number(item.get("gross_profit")),
                    "units_sold": safe_number(
                        get_value(item, "units_sold", "quantity")
                    ),
                }
                for item in data
                if isinstance(item, dict)
            ]

            chart = build_bar_chart(
                title="Product performance",
                description="Compare revenue and gross profit across products.",
                data=chart_data,
                x_key="name",
                series=[
                    {"key": "revenue", "label": "Revenue", "format": "currency"},
                    {"key": "gross_profit", "label": "Gross profit", "format": "currency"},
                ],
            )

            if chart:
                charts.append(chart)

        # CATEGORY PERFORMANCE

        elif name == "get_category_analytics" and isinstance(data, list):

            chart_data = [
                {
                    "name": item.get("category", "Unknown"),
                    "revenue": safe_number(item.get("revenue")),
                    "units_sold": safe_number(item.get("units_sold")),
                }
                for item in data
                if isinstance(item, dict)
            ]

            chart = build_bar_chart(
                title="Category performance",
                description="Revenue generated by each product category.",
                data=chart_data,
                x_key="name",
                series=[
                    {"key": "revenue", "label": "Revenue", "format": "currency"}
                ],
            )

            if chart:
                charts.append(chart)

        # EMPLOYEE PERFORMANCE

        elif name == "get_employee_sales" and isinstance(data, list):

            chart_data = [
                {
                    "name": get_value(
                        item,
                        "employee",
                        "employee_name",
                        default="Unknown",
                    ),
                    "revenue": safe_number(item.get("revenue")),
                    "orders": safe_number(
                        get_value(item, "orders", "total_orders")
                    ),
                }
                for item in data
                if isinstance(item, dict)
            ]

            chart = build_bar_chart(
                title="Employee sales performance",
                description="Compare sales revenue by employee.",
                data=chart_data,
                x_key="name",
                series=[
                    {"key": "revenue", "label": "Revenue", "format": "currency"}
                ],
            )

            if chart:
                charts.append(chart)

    return charts


# ---------------------------------------------------------
# INVENTORY ATTENTION
# ---------------------------------------------------------

def build_attention_items(tool_results: list[dict]) -> list[dict]:

    attention = []

    for record in tool_results:

        name = record.get("tool_name")
        data = unwrap_tool_data(record.get("data"))

        if name == "get_low_stock_products" and isinstance(data, list):

            for item in data:

                if not isinstance(item, dict):
                    continue

                quantity = safe_number(item.get("quantity"))
                reorder_level = safe_number(item.get("reorder_level"))

                if quantity <= 0:
                    severity = "critical"
                    message = "Out of stock"

                elif quantity <= reorder_level * 0.5:
                    severity = "high"
                    message = "Stock critically low"

                else:
                    severity = "medium"
                    message = "Below reorder level"

                attention.append({
                    "severity": severity,
                    "title": message,
                    "description": (
                        f"{item.get('product', 'Unknown product')} "
                        f"at {item.get('outlet', 'Unknown outlet')}: "
                        f"{quantity:g} units remaining; "
                        f"reorder level is {reorder_level:g}."
                    ),
                    "source": name,
                })

        elif name == "get_monthly_sales" and isinstance(data, list):

            if not data:
                attention.append({
                    "severity": "high",
                    "title": "No sales recorded",
                    "description": (
                        "No monthly sales records were returned "
                        "for the requested reporting period."
                    ),
                    "source": name,
                })

    return attention


# ---------------------------------------------------------
# COMPLETE VISUAL RESPONSE
# ---------------------------------------------------------

def build_visual_response(
    tool_results: list[dict],
    question: str = "",
) -> dict[str, Any]:
    """
    Build visual components according to the user's request.

    Attention items are retained because they represent
    important operational warnings, not decorative visuals.
    """

    intent = detect_visualization_intent(question)

    return {
        "kpis": (
            build_kpis(tool_results)
            if intent["kpis"]
            else []
        ),
        "tables": (
            build_comparison_tables(tool_results)
            if intent["tables"]
            else []
        ),
        "charts": (
            build_visualizations(tool_results)
            if intent["charts"]
            else []
        ),
        "attention": build_attention_items(tool_results),
    }
