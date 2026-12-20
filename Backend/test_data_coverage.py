
from app.database.connection import SessionLocal
from app.ai.tool_registry import run_tool


def main():
    db = SessionLocal()

    try:
        result = run_tool(
            db=db,
            tool_name="get_sales_summary",
            arguments={
                "start_date": "2026-01-01",
                "end_date": "2026-12-31",
            },
        )

        print("\nSALES SUMMARY:")
        print(result)

        print("\nDATA COVERAGE:")
        print(result["data_coverage"])

        assert "data_coverage" in result

        assert (
            result["data_coverage"]["latest_transaction_date"]
            is not None
        )

        print("\nData coverage test passed.")

    finally:
        db.close()


if __name__ == "__main__":
    main()
