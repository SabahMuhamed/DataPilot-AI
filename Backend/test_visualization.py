
from app.database.connection import SessionLocal
from app.ai.tool_registry import run_tool
from app.analytics.visualization import build_visual_response


def main():

    db = SessionLocal()

    try:

        tool_results = []

        tests = [
            (
                "get_sales_summary",
                {
                    "start_date": "2026-01-01",
                    "end_date": "2026-12-20",
                },
            ),
            (
                "get_outlet_analytics",
                {
                    "start_date": "2026-01-01",
                    "end_date": "2026-12-20",
                },
            ),
            (
                "get_top_products",
                {
                    "start_date": "2026-01-01",
                    "end_date": "2026-12-20",
                    "limit": 5,
                    "sort_by": "revenue",
                },
            ),
            (
                "get_low_stock_products",
                {},
            ),
        ]

        for tool_name, arguments in tests:

            print(f"\nRunning: {tool_name}")

            result = run_tool(
                db,
                tool_name,
                arguments,
            )

            tool_results.append({
                "tool_name": tool_name,
                "arguments": arguments,
                "data": result,
            })

            print("SUCCESS")

        visual_response = build_visual_response(
            tool_results
        )

        print("\n" + "=" * 60)
        print("VISUALIZATION RESULTS")
        print("=" * 60)

        print("\nKPI CARDS:")
        for item in visual_response["kpis"]:
            print(item)

        print("\nCHARTS:")
        for chart in visual_response["charts"]:
            print(
                chart["title"],
                "| Data points:",
                len(chart["data"]),
            )

        print("\nATTENTION:")
        for item in visual_response["attention"]:
            print(item)

        print("\nTEST COMPLETED")

    finally:
        db.close()


if __name__ == "__main__":
    main()
