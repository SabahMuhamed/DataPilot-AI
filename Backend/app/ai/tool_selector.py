
import re


TOOL_GROUPS = {
    "sales": {
        "get_sales_summary",
        "get_monthly_sales",
    },
    "outlets": {
        "get_outlet_analytics",
    },
    "products": {
        "get_top_products",
    },
    "categories": {
        "get_category_analytics",
    },
    "inventory": {
        "get_inventory_summary",
        "get_low_stock_products",
    },
    "employees": {
        "get_employee_summary",
        "get_employee_sales",
        "get_employee_directory",
    },
}


FOLLOW_UP_PATTERNS = [
    r"^(and|also)\b",
    r"^(what|how) about\b",
    r"^(compare that|compare those|show that again)\b",
    r"^(same|similar|previous|above|earlier)\b",
    r"^(why is that|what does that|can you explain that)\b",
    r"^(there|those|these)\b",
]


TOPIC_PATTERNS = {
    "sales": [
        r"\bsales?\b",
        r"\brevenue\b",
        r"\bturnover\b",
        r"\bprofit\b",
        r"\border value\b",
        r"\baverage order\b",
        r"\bmonthly\b",
        r"\btransactions?\b",
    ],
    "outlets": [
        r"\boutlets?\b",
        r"\bbranches?\b",
        r"\bstores?\b",
        r"\blocations?\b",
        r"\bcities\b",
        r"\bcity\b",
        r"\bregions?\b",
    ],
    "products": [
        r"\bbest[- ]selling\b",
        r"\btop[- ]selling\b",
        r"\btop(?:\s+\d+)?\s+products?\b",
        r"\bmost sold\b",
        r"\bproduct rankings?\b",
        r"\bproduct performance\b",
    ],
    "categories": [
        r"\bcategories\b",
        r"\bcategory\b",
    ],
    "inventory": [
        r"\binventory\b",
        r"\bstock\b",
        r"\bstocks\b",
        r"\bwarehouse\b",
        r"\blow stock\b",
        r"\bout of stock\b",
        r"\bavailable quantity\b",
        r"\bstock levels?\b",
    ],
    "employees": [
        r"\bemployees?\b",
        r"\bstaff\b",
        r"\bworkforce\b",
        r"\bsalaries\b",
        r"\bsalary\b",
        r"\bdepartments?\b",
        r"\battendance\b",
        r"\bemployee performance\b",
        r"\bteam members?\b",
        r"\bassigned outlet\b",
        r"\bassigned branch\b",
        r"\bemployee location\b",
        r"\bwho works\b",
        r"\bpeople working\b",
        r"\bdesignation\b",
        r"\bjoining date\b",
        r"\bassigned\b",
        r"\bassignment\b",
        r"\bwhere is\b",
        r"\bwhere does\b",
        r"\bworks at\b",
        r"\bwork at\b",
        r"\bworking at\b",
    ],
}


EMPLOYEE_DIRECTORY_PATTERNS = [
    r"\bassigned\b",
    r"\bassignment\b",
    r"\bwhere is\b",
    r"\bwhere does\b",
    r"\bworks at\b",
    r"\bwork at\b",
    r"\bworking at\b",
    r"\bwho works\b",
    r"\bemployee location\b",
    r"\bdesignation\b",
    r"\bjoining date\b",
    r"\bemployee details?\b",
    r"\bemployee information\b",
    r"\bemployee profile\b",
    r"\bshow employees?\b",
    r"\blist employees?\b",
]


EMPLOYEE_SALES_PATTERNS = [
    r"\bemployee sales\b",
    r"\bsales by employee\b",
    r"\bemployee revenue\b",
    r"\bsales performance\b",
    r"\bbest salesperson\b",
    r"\btop salesperson\b",
    r"\btop sales employee\b",
]


def _get_declaration_name(declaration):
    if isinstance(declaration, dict):
        return declaration.get("name")

    return getattr(declaration, "name", None)


def select_function_declarations(question, all_declarations):
    """
    Select relevant Gemini function declarations.
    """

    declarations = list(all_declarations)

    if not question or not isinstance(question, str):
        return declarations

    normalized = re.sub(
        r"\s+",
        " ",
        question.lower().strip()
    )

    if not normalized:
        return declarations

    # Preserve all tools for contextual follow-ups.
    for pattern in FOLLOW_UP_PATTERNS:
        if re.search(pattern, normalized):
            return declarations

    # Employee sales queries take priority over general sales.
    is_employee_sales_query = any(
        re.search(pattern, normalized)
        for pattern in EMPLOYEE_SALES_PATTERNS
    )

    if is_employee_sales_query:
        selected_names = {"get_employee_sales"}

        return [
            declaration
            for declaration in declarations
            if _get_declaration_name(declaration) in selected_names
        ]

    # Detect relevant topics.
    selected_categories = set()

    for category, patterns in TOPIC_PATTERNS.items():
        if any(
            re.search(pattern, normalized)
            for pattern in patterns
        ):
            selected_categories.add(category)

    # Unknown topic fallback.
    if not selected_categories:
        return declarations

    selected_names = set()

    for category in selected_categories:

        if category != "employees":
            selected_names.update(
                TOOL_GROUPS.get(category, set())
            )
            continue

        is_directory_query = any(
            re.search(pattern, normalized)
            for pattern in EMPLOYEE_DIRECTORY_PATTERNS
        )

        if is_directory_query:
            selected_names.add("get_employee_directory")
        else:
            selected_names.add("get_employee_summary")

    selected = [
        declaration
        for declaration in declarations
        if _get_declaration_name(declaration) in selected_names
    ]

    return selected if selected else declarations
