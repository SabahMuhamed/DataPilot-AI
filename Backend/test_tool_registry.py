
from datetime import date

from pydantic import ValidationError

from app.database.connection import SessionLocal
from app.ai.tool_registry import run_tool


def test_valid_tool(db):
    result = run_tool(
        db,
        "get_sales_summary",
        {
            "start_date": "2026-01-01",
            "end_date": "2026-12-19",
            "outlet_id": 1,
        },
    )

    print("\nVALID TOOL RESULT:")
    print(result)


def test_invalid_tool(db):
    try:
        run_tool(db, "delete_all_sales", {})
    except ValueError as error:
        print("\nINVALID TOOL BLOCKED:")
        print(error)


def test_invalid_limit(db):
    try:
        run_tool(
            db,
            "get_top_products",
            {"limit": 5000},
        )
    except ValidationError as error:
        print("\nINVALID LIMIT BLOCKED:")
        print(error)


def test_invalid_outlet(db):
    try:
        run_tool(
            db,
            "get_sales_summary",
            {"outlet_id": 99999},
        )
    except ValueError as error:
        print("\nINVALID OUTLET BLOCKED:")
        print(error)


def test_invalid_dates(db):
    try:
        run_tool(
            db,
            "get_sales_summary",
            {
                "start_date": "2026-12-19",
                "end_date": "2026-01-01",
            },
        )
    except ValidationError as error:
        print("\nINVALID DATE RANGE BLOCKED:")
        print(error)


def main():
    db = SessionLocal()

    try:
        test_valid_tool(db)
        test_invalid_tool(db)
        test_invalid_limit(db)
        test_invalid_outlet(db)
        test_invalid_dates(db)

        print("\nAll security tests completed.")

    finally:
        db.close()


if __name__ == "__main__":
    main()
