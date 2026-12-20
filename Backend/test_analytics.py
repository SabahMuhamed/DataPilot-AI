
import json
from datetime import date

from app.database.connection import SessionLocal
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
)


def print_section(title, data):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)
    print(json.dumps(data, indent=2, default=str))


def main():
    db = SessionLocal()

    try:
        # 1. Overall sales
        print_section(
            "OVERALL SALES SUMMARY",
            get_sales_summary(db)
        )

        # 2. Sales for 2026
        print_section(
            "2026 SALES SUMMARY",
            get_sales_summary(
                db,
                start_date=date(2026, 1, 1),
                end_date=date(2026, 12, 19),
            )
        )

        # 3. Monthly trends
        print_section(
            "MONTHLY SALES",
            get_monthly_sales(
                db,
                start_date=date(2026, 1, 1),
                end_date=date(2026, 12, 19),
            )
        )

        # 4. Outlet comparison
        print_section(
            "OUTLET PERFORMANCE",
            get_outlet_analytics(db)
        )

        # 5. Top products
        print_section(
            "TOP 5 PRODUCTS",
            get_top_products(db, limit=5)
        )

        # 6. Category performance
        print_section(
            "CATEGORY PERFORMANCE",
            get_category_analytics(db)
        )

        # 7. Inventory
        print_section(
            "INVENTORY SUMMARY",
            get_inventory_summary(db)
        )

        print_section(
            "LOW STOCK PRODUCTS",
            get_low_stock_products(db)
        )

        # 8. HR analytics
        print_section(
            "DEPARTMENT EMPLOYEE SUMMARY",
            get_employee_summary(db)
        )

        # 9. Employee sales
        print_section(
            "EMPLOYEE SALES PERFORMANCE",
            get_employee_sales(db)
        )

        print("\nAll analytics tests completed successfully.")

    finally:
        db.close()


if __name__ == "__main__":
    main()
