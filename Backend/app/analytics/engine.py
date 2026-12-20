
from datetime import date, datetime, time, timedelta
from decimal import Decimal

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.models.entities import (
    Category,
    Department,
    Employee,
    Inventory,
    Outlet,
    Product,
    Sale,
    SaleItem,
    Outlet,
)


# --------------------------------------------------
# COMMON HELPERS
# --------------------------------------------------

def to_number(value):
    """Convert Decimal and database numeric values into JSON-friendly numbers."""
    if value is None:
        return 0.0

    return float(value)


def date_filters(start_date=None, end_date=None):
    """
    Build inclusive date filters.

    Example:
    start_date = 2026-01-01
    end_date   = 2026-01-31

    Includes the entire end date.
    """

    filters = []

    if start_date:
        filters.append(
            Sale.sale_date >= datetime.combine(start_date, time.min)
        )

    if end_date:
        filters.append(
            Sale.sale_date < datetime.combine(
                end_date + timedelta(days=1),
                time.min
            )
        )

    return filters


def validate_dates(start_date=None, end_date=None):
    if start_date and end_date and start_date > end_date:
        raise ValueError("Start date cannot be after end date.")


def sales_filters(start_date=None, end_date=None, outlet_id=None):
    validate_dates(start_date, end_date)

    filters = [Sale.status == "completed"]

    filters.extend(date_filters(start_date, end_date))

    if outlet_id is not None:
        filters.append(Sale.outlet_id == outlet_id)

    return filters




# --------------------------------------------------
# DATA COVERAGE
# --------------------------------------------------

def get_sales_data_coverage(
    db: Session,
    start_date=None,
    end_date=None,
    outlet_id=None,
):
    """
    Return the actual transaction coverage for the
    requested reporting period.
    """

    filters = sales_filters(
        start_date,
        end_date,
        outlet_id,
    )

    statement = (
        select(
            func.min(Sale.sale_date).label("first_transaction"),
            func.max(Sale.sale_date).label("latest_transaction"),
            func.count(func.distinct(Sale.id)).label("transaction_count"),
        )
        .where(*filters)
    )

    result = db.execute(statement).mappings().one()

    first_transaction = result["first_transaction"]
    latest_transaction = result["latest_transaction"]

    return {
        "requested_start_date": (
            start_date.isoformat() if start_date else None
        ),
        "requested_end_date": (
            end_date.isoformat() if end_date else None
        ),
        "first_transaction_date": (
            first_transaction.date().isoformat()
            if first_transaction else None
        ),
        "latest_transaction_date": (
            latest_transaction.date().isoformat()
            if latest_transaction else None
        ),
        "transaction_count": int(
            result["transaction_count"] or 0
        ),
    }

# --------------------------------------------------
# 1. SALES SUMMARY
# --------------------------------------------------

def get_sales_summary(
    db: Session,
    start_date=None,
    end_date=None,
    outlet_id=None,
):
    filters = sales_filters(start_date, end_date, outlet_id)

    revenue = func.coalesce(
        func.sum(SaleItem.quantity * SaleItem.unit_price), 0
    )

    cost = func.coalesce(
        func.sum(SaleItem.quantity * SaleItem.unit_cost), 0
    )

    units = func.coalesce(func.sum(SaleItem.quantity), 0)

    statement = (
        select(
            func.count(func.distinct(Sale.id)).label("total_orders"),
            units.label("units_sold"),
            revenue.label("total_revenue"),
            cost.label("total_cost"),
            (revenue - cost).label("gross_profit"),
        )
        .select_from(Sale)
        .join(SaleItem, SaleItem.sale_id == Sale.id)
        .where(*filters)
    )

    result = db.execute(statement).mappings().one()

    total_orders = int(result["total_orders"] or 0)
    total_revenue = to_number(result["total_revenue"])
    total_cost = to_number(result["total_cost"])
    gross_profit = to_number(result["gross_profit"])

    return {
        "total_orders": total_orders,
        "units_sold": int(result["units_sold"] or 0),
        "total_revenue": round(total_revenue, 2),
        "total_cost": round(total_cost, 2),
        "gross_profit": round(gross_profit, 2),
        "average_order_value": round(
            total_revenue / total_orders, 2
        ) if total_orders else 0,
    }


# --------------------------------------------------
# 2. MONTHLY SALES
# --------------------------------------------------

def get_monthly_sales(
    db: Session,
    start_date=None,
    end_date=None,
    outlet_id=None,
):
    filters = sales_filters(start_date, end_date, outlet_id)

    month = func.date_trunc("month", Sale.sale_date)

    statement = (
        select(
            month.label("month"),
            func.count(func.distinct(Sale.id)).label("orders"),
            func.sum(SaleItem.quantity).label("units_sold"),
            func.sum(
                SaleItem.quantity * SaleItem.unit_price
            ).label("revenue"),
        )
        .select_from(Sale)
        .join(SaleItem, SaleItem.sale_id == Sale.id)
        .where(*filters)
        .group_by(month)
        .order_by(month)
    )

    results = db.execute(statement).mappings().all()

    return [
        {
            "month": row["month"].strftime("%Y-%m"),
            "orders": int(row["orders"] or 0),
            "units_sold": int(row["units_sold"] or 0),
            "revenue": round(to_number(row["revenue"]), 2),
        }
        for row in results
    ]


# --------------------------------------------------
# 3. OUTLET ANALYTICS
# --------------------------------------------------

def get_outlet_analytics(
    db: Session,
    start_date=None,
    end_date=None,
):
    filters = sales_filters(start_date, end_date)

    statement = (
        select(
            Outlet.id.label("outlet_id"),
            Outlet.name.label("outlet"),
            Outlet.city.label("city"),
            func.count(func.distinct(Sale.id)).label("orders"),
            func.sum(SaleItem.quantity).label("units_sold"),
            func.sum(
                SaleItem.quantity * SaleItem.unit_price
            ).label("revenue"),
            func.sum(
                SaleItem.quantity *
                (SaleItem.unit_price - SaleItem.unit_cost)
            ).label("gross_profit"),
        )
        .select_from(Sale)
        .join(SaleItem, SaleItem.sale_id == Sale.id)
        .join(Outlet, Outlet.id == Sale.outlet_id)
        .where(*filters)
        .group_by(Outlet.id, Outlet.name, Outlet.city)
        .order_by(func.sum(
            SaleItem.quantity * SaleItem.unit_price
        ).desc())
    )

    results = db.execute(statement).mappings().all()

    return [
        {
            "outlet_id": row["outlet_id"],
            "outlet": row["outlet"],
            "city": row["city"],
            "orders": int(row["orders"] or 0),
            "units_sold": int(row["units_sold"] or 0),
            "revenue": round(to_number(row["revenue"]), 2),
            "gross_profit": round(to_number(row["gross_profit"]), 2),
        }
        for row in results
    ]


# --------------------------------------------------
# 4. PRODUCT ANALYTICS
# --------------------------------------------------

def get_top_products(
    db: Session,
    start_date=None,
    end_date=None,
    outlet_id=None,
    limit=10,
    sort_by="revenue",
):
    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100.")

    if sort_by not in ("revenue", "quantity", "profit"):
        raise ValueError("Invalid product sorting option.")

    filters = sales_filters(start_date, end_date, outlet_id)

    revenue = func.sum(
        SaleItem.quantity * SaleItem.unit_price
    )

    quantity = func.sum(SaleItem.quantity)

    profit = func.sum(
        SaleItem.quantity *
        (SaleItem.unit_price - SaleItem.unit_cost)
    )

    sort_expression = {
        "revenue": revenue,
        "quantity": quantity,
        "profit": profit,
    }[sort_by]

    statement = (
        select(
            Product.id.label("product_id"),
            Product.name.label("product"),
            Category.name.label("category"),
            quantity.label("units_sold"),
            revenue.label("revenue"),
            profit.label("gross_profit"),
        )
        .select_from(SaleItem)
        .join(Sale, Sale.id == SaleItem.sale_id)
        .join(Product, Product.id == SaleItem.product_id)
        .join(Category, Category.id == Product.category_id)
        .where(*filters)
        .group_by(Product.id, Product.name, Category.name)
        .order_by(sort_expression.desc())
        .limit(limit)
    )

    results = db.execute(statement).mappings().all()

    return [
        {
            "product_id": row["product_id"],
            "product": row["product"],
            "category": row["category"],
            "units_sold": int(row["units_sold"] or 0),
            "revenue": round(to_number(row["revenue"]), 2),
            "gross_profit": round(to_number(row["gross_profit"]), 2),
        }
        for row in results
    ]


# --------------------------------------------------
# 5. CATEGORY ANALYTICS
# --------------------------------------------------

def get_category_analytics(
    db: Session,
    start_date=None,
    end_date=None,
    outlet_id=None,
):
    filters = sales_filters(start_date, end_date, outlet_id)

    revenue = func.sum(
        SaleItem.quantity * SaleItem.unit_price
    )

    statement = (
        select(
            Category.id.label("category_id"),
            Category.name.label("category"),
            func.sum(SaleItem.quantity).label("units_sold"),
            revenue.label("revenue"),
        )
        .select_from(SaleItem)
        .join(Sale, Sale.id == SaleItem.sale_id)
        .join(Product, Product.id == SaleItem.product_id)
        .join(Category, Category.id == Product.category_id)
        .where(*filters)
        .group_by(Category.id, Category.name)
        .order_by(revenue.desc())
    )

    results = db.execute(statement).mappings().all()

    return [
        {
            "category_id": row["category_id"],
            "category": row["category"],
            "units_sold": int(row["units_sold"] or 0),
            "revenue": round(to_number(row["revenue"]), 2),
        }
        for row in results
    ]


# --------------------------------------------------
# 6. INVENTORY ANALYTICS
# --------------------------------------------------

def get_inventory_summary(db: Session, outlet_id=None):
    statement = (
        select(
            func.count(Inventory.id).label("product_records"),
            func.sum(Inventory.quantity).label("total_units"),
            func.sum(
                case(
    (Inventory.quantity <= Inventory.reorder_level, 1),
    else_=0,
)
            ).label("low_stock_records"),
        )
    )

    if outlet_id is not None:
        statement = statement.where(Inventory.outlet_id == outlet_id)

    result = db.execute(statement).mappings().one()

    return {
        "product_records": int(result["product_records"] or 0),
        "total_units": int(result["total_units"] or 0),
        "low_stock_records": int(result["low_stock_records"] or 0),
    }


def get_low_stock_products(db: Session, outlet_id=None):
    statement = (
        select(
            Inventory.id,
            Outlet.name.label("outlet"),
            Product.name.label("product"),
            Inventory.quantity,
            Inventory.reorder_level,
        )
        .join(Outlet, Outlet.id == Inventory.outlet_id)
        .join(Product, Product.id == Inventory.product_id)
        .where(Inventory.quantity <= Inventory.reorder_level)
        .order_by(Inventory.quantity.asc())
    )

    if outlet_id is not None:
        statement = statement.where(Inventory.outlet_id == outlet_id)

    results = db.execute(statement).mappings().all()

    return [
        {
            "inventory_id": row["id"],
            "outlet": row["outlet"],
            "product": row["product"],
            "quantity": row["quantity"],
            "reorder_level": row["reorder_level"],
        }
        for row in results
    ]


# --------------------------------------------------
# 7. EMPLOYEE ANALYTICS
# --------------------------------------------------

def get_employee_summary(db: Session):
    statement = (
        select(
            Department.id.label("department_id"),
            Department.name.label("department"),
            func.count(Employee.id).label("employee_count"),
            func.coalesce(func.sum(Employee.salary), 0).label("total_salary"),
            func.coalesce(func.avg(Employee.salary), 0).label("average_salary"),
        )
        .select_from(Department)
        .outerjoin(Employee, Employee.department_id == Department.id)
        .group_by(Department.id, Department.name)
        .order_by(Department.name)
    )

    results = db.execute(statement).mappings().all()

    return [
        {
            "department_id": row["department_id"],
            "department": row["department"],
            "employee_count": int(row["employee_count"] or 0),
            "total_salary": round(to_number(row["total_salary"]), 2),
            "average_salary": round(to_number(row["average_salary"]), 2),
        }
        for row in results
    ]


def get_employee_sales(
    db: Session,
    start_date=None,
    end_date=None,
):
    filters = sales_filters(start_date, end_date)

    revenue = func.sum(
        SaleItem.quantity * SaleItem.unit_price
    )

    statement = (
        select(
            Employee.id.label("employee_id"),
            Employee.name.label("employee"),
            Department.name.label("department"),
            func.count(func.distinct(Sale.id)).label("orders"),
            revenue.label("revenue"),
        )
        .select_from(Sale)
        .join(SaleItem, SaleItem.sale_id == Sale.id)
        .join(Employee, Employee.id == Sale.employee_id)
        .join(Department, Department.id == Employee.department_id)
        .where(*filters)
        .group_by(Employee.id, Employee.name, Department.name)
        .order_by(revenue.desc())
    )

    results = db.execute(statement).mappings().all()

    return [
        {
            "employee_id": row["employee_id"],
            "employee": row["employee"],
            "department": row["department"],
            "orders": int(row["orders"] or 0),
            "revenue": round(to_number(row["revenue"]), 2),
        }
        for row in results
    ]


def get_employee_directory(
    db,
    outlet_id=None,
    city=None,
    department=None,
    employee_name=None,
    limit=50,
):
    """
    Returns employee directory information, including the employee's
    assigned outlet.

    Employee.outlet_id represents the assigned outlet.
    It is not the same as Sale.outlet_id.
    """

    statement = (
        select(
            Employee.id.label("employee_id"),
            Employee.name.label("employee"),
            Employee.designation.label("designation"),
            Employee.salary.label("salary"),
            Employee.joining_date.label("joining_date"),
            Department.id.label("department_id"),
            Department.name.label("department"),
            Outlet.id.label("outlet_id"),
            Outlet.name.label("outlet"),
            Outlet.city.label("city"),
        )
        .outerjoin(
            Department,
            Employee.department_id == Department.id,
        )
        .outerjoin(
            Outlet,
            Employee.outlet_id == Outlet.id,
        )
    )

    if outlet_id is not None:
        statement = statement.where(Employee.outlet_id == outlet_id)

    if city:
        statement = statement.where(
            Outlet.city.ilike(f"%{city.strip()}%")
        )

    if department:
        statement = statement.where(
            Department.name.ilike(f"%{department.strip()}%")
        )

    if employee_name:
        statement = statement.where(
            Employee.name.ilike(f"%{employee_name.strip()}%")
        )

    statement = (
        statement
        .order_by(Employee.name.asc())
        .limit(limit)
    )

    rows = db.execute(statement).mappings().all()

    return [
        {
            "employee_id": row["employee_id"],
            "employee": row["employee"],
            "designation": row["designation"],
            "salary": float(row["salary"]) if row["salary"] is not None else None,
            "joining_date": (
                row["joining_date"].isoformat()
                if row["joining_date"] is not None
                else None
            ),
            "department_id": row["department_id"],
            "department": row["department"],
            "outlet_id": row["outlet_id"],
            "outlet": row["outlet"],
            "city": row["city"],
            "outlet_assignment": (
                "Assigned"
                if row["outlet_id"] is not None
                else "Not assigned"
            ),
        }
        for row in rows
    ]
