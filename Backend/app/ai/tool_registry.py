
from app.analytics.engine import (
    get_sales_summary,
    get_monthly_sales,
    get_outlet_analytics,
    get_top_products,
    get_category_analytics,
    get_inventory_summary,
    get_low_stock_products,
    get_employee_summary,
    get_employee_sales,
    get_employee_directory,
    get_sales_data_coverage,
)

from app.query_engine.validators import (
    validate_outlet_id,
    validate_date_range,
)

from app.schemas.analytics import (
    DateRangeRequest,
    SalesRequest,
    ProductRequest,
    InventoryRequest,
    EmployeeDirectoryRequest,
    EmptyRequest,
)

from app.ai.analytics_cache import (
    _make_cache_key,
    get_cached_result,
    set_cached_result,
)


# ---------------------------------------------------------
# TOOL REGISTRY
# ---------------------------------------------------------

TOOLS = {
    "get_sales_summary": (
        SalesRequest,
        get_sales_summary,
    ),

    "get_monthly_sales": (
        SalesRequest,
        get_monthly_sales,
    ),

    "get_outlet_analytics": (
        DateRangeRequest,
        get_outlet_analytics,
    ),

    "get_top_products": (
        ProductRequest,
        get_top_products,
    ),

    "get_category_analytics": (
        SalesRequest,
        get_category_analytics,
    ),

    "get_inventory_summary": (
        InventoryRequest,
        get_inventory_summary,
    ),

    "get_low_stock_products": (
        InventoryRequest,
        get_low_stock_products,
    ),

    "get_employee_summary": (
        EmptyRequest,
        get_employee_summary,
    ),

    "get_employee_sales": (
        DateRangeRequest,
        get_employee_sales,
    ),

    "get_employee_directory": (
        EmployeeDirectoryRequest,
        get_employee_directory,
    ),
}


# ---------------------------------------------------------
# DATE-BASED TOOLS
# ---------------------------------------------------------

DATE_BASED_TOOLS = {
    "get_sales_summary",
    "get_monthly_sales",
    "get_outlet_analytics",
    "get_top_products",
    "get_category_analytics",
    "get_employee_sales",
}


# ---------------------------------------------------------
# TOOL EXECUTION
# ---------------------------------------------------------

def run_tool(db, tool_name: str, arguments: dict):
    """
    Execute an allowlisted analytics tool.

    1. Validate tool name and arguments.
    2. Validate outlet and date parameters.
    3. Check the analytics cache.
    4. Execute analytics on a cache miss.
    5. Attach data coverage metadata to date-based tools.
    6. Cache successful results.
    """

    if tool_name not in TOOLS:
        raise ValueError(
            f"Unsupported analytics tool: {tool_name}"
        )

    if not isinstance(arguments, dict):
        raise ValueError(
            "Tool arguments must be an object."
        )

    schema, function = TOOLS[tool_name]

    # Validate arguments before cache lookup.
    validated = schema.model_validate(arguments)
    params = validated.model_dump()

    # Validate outlet IDs when provided.
    if params.get("outlet_id") is not None:
        validate_outlet_id(
            db,
            params["outlet_id"],
        )

    # Validate date ranges.
    validate_date_range(
        params.get("start_date"),
        params.get("end_date"),
    )

    # Build cache key from normalized parameters.
    cache_key = _make_cache_key(
        tool_name,
        params,
        db,
    )

    # Check cache.
    cached_result = get_cached_result(cache_key)

    if cached_result is not None:
        print(
            f"[DataPilot Cache] HIT: {tool_name}"
        )
        return cached_result

    print(
        f"[DataPilot Cache] MISS: {tool_name}"
    )

    # Execute analytics function.
    result = function(
        db,
        **params,
    )

    # Attach coverage only to date-based tools.
    if tool_name in DATE_BASED_TOOLS:

        coverage = get_sales_data_coverage(
            db=db,
            start_date=params.get("start_date"),
            end_date=params.get("end_date"),
            outlet_id=params.get("outlet_id"),
        )

        if isinstance(result, list):
            result = {
                "results": result,
                "data_coverage": coverage,
            }

        elif isinstance(result, dict):
            result = {
                **result,
                "data_coverage": coverage,
            }

    # Cache successful results.
    set_cached_result(
        cache_key,
        result,
    )

    return result


# ---------------------------------------------------------
# AVAILABLE TOOLS
# ---------------------------------------------------------

def get_available_tools():
    return [
        {
            "name": "get_sales_summary",
            "description": "Get total orders, units, revenue, cost and gross profit.",
        },
        {
            "name": "get_monthly_sales",
            "description": "Get monthly sales and revenue trends.",
        },
        {
            "name": "get_outlet_analytics",
            "description": "Compare revenue and sales performance across outlets.",
        },
        {
            "name": "get_top_products",
            "description": "Get top products by revenue, quantity or profit.",
        },
        {
            "name": "get_category_analytics",
            "description": "Compare sales performance by product category.",
        },
        {
            "name": "get_inventory_summary",
            "description": "Get overall inventory quantities and low-stock counts.",
        },
        {
            "name": "get_low_stock_products",
            "description": "List products at or below their reorder level.",
        },
        {
            "name": "get_employee_summary",
            "description": "Get employee counts and salary summaries by department.",
        },
        {
            "name": "get_employee_sales",
            "description": "Get sales performance by employee.",
        },
        {
            "name": "get_employee_directory",
            "description": "Look up individual employees, designations, departments and their assigned outlets.",
        },
    ]
