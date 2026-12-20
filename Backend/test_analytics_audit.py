
from pprint import pprint

from app.database.connection import SessionLocal
from app.ai.tool_registry import run_tool


tests = [
    (
        "Sales summary",
        "get_sales_summary",
        {
            "start_date": "2026-01-01",
            "end_date": "2026-12-19",
        },
    ),
    (
        "Top 5 products",
        "get_top_products",
        {
            "start_date": "2026-01-01",
            "end_date": "2026-12-19",
            "limit": 5,
            "sort_by": "revenue",
        },
    ),
    (
        "Outlet comparison",
        "get_outlet_analytics",
        {
            "start_date": "2026-01-01",
            "end_date": "2026-12-19",
        },
    ),
    (
        "Employee performance",
        "get_employee_sales",
        {
            "start_date": "2026-01-01",
            "end_date": "2026-12-19",
        },
    ),
]

def main():
    db = SessionLocal()

    try:
        for title, tool_name, arguments in tests:
            print("\n" + "=" * 65)
            print(title)
            print("=" * 65)

            result = run_tool(db, tool_name, arguments)
            pprint(result, sort_dicts=False)

    finally:
        db.close()


if __name__ == "__main__":
    main()
