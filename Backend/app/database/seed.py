
import random

from datetime import date, datetime, timedelta
from decimal import Decimal

from sqlalchemy import select, func, inspect

from app.database.connection import Base, engine, SessionLocal
from app.models.entities import (
    User, Conversation, Message,
    Region, Outlet, Department, Employee,
    Category, Product, Sale, SaleItem, Inventory,
)


randomizer = random.Random(42)


# ---------------------------------------------------------
# DATABASE SCHEMA UPDATE
# ---------------------------------------------------------

def ensure_visualizations_column():
    """
    Add the visualizations JSON column to existing databases
    without deleting existing messages or demo data.
    """

    inspector = inspect(engine)

    if not inspector.has_table("messages"):
        print("Messages table does not exist yet.")
        return

    columns = {
        column["name"]
        for column in inspector.get_columns("messages")
    }

    if "visualizations" in columns:
        print("Messages.visualizations column already exists.")
        return

    with engine.begin() as connection:
        connection.exec_driver_sql(
            "ALTER TABLE messages ADD COLUMN visualizations JSON"
        )

    print("Added messages.visualizations column successfully.")


# ---------------------------------------------------------
# SEED DATABASE
# ---------------------------------------------------------

def seed_database():
    Base.metadata.create_all(bind=engine)
    ensure_visualizations_column()

    with SessionLocal() as db:
        existing_regions = db.scalar(
            select(func.count(Region.id))
        )

        if existing_regions:
            print("Database already contains demo data. No changes made.")
            return

        regions = [
            Region(name="North Kerala"),
            Region(name="Central Kerala"),
            Region(name="South Kerala"),
            Region(name="Karnataka"),
        ]
        db.add_all(regions)
        db.flush()

        outlets = [
            Outlet(name="Kozhikode Central", city="Kozhikode", region_id=regions[0].id),
            Outlet(name="Malappuram Store", city="Malappuram", region_id=regions[0].id),
            Outlet(name="Kochi Main", city="Kochi", region_id=regions[1].id),
            Outlet(name="Bengaluru Branch", city="Bengaluru", region_id=regions[3].id),
        ]
        db.add_all(outlets)
        db.flush()

        departments = [
            Department(name="Sales"),
            Department(name="Finance"),
            Department(name="Human Resources"),
            Department(name="IT"),
            Department(name="Operations"),
        ]
        db.add_all(departments)
        db.flush()

        employees = [
            Employee(
                name="Arun Kumar",
                designation="Sales Manager",
                salary=Decimal("45000"),
                department_id=departments[0].id,
                outlet_id=outlets[0].id,
                joining_date=date(2023, 3, 15),
            ),
            Employee(
                name="Meera Nair",
                designation="Sales Executive",
                salary=Decimal("28000"),
                department_id=departments[0].id,
                outlet_id=outlets[1].id,
                joining_date=date(2024, 1, 10),
            ),
            Employee(
                name="Rahul Das",
                designation="Sales Executive",
                salary=Decimal("30000"),
                department_id=departments[0].id,
                outlet_id=outlets[2].id,
                joining_date=date(2022, 8, 1),
            ),
            Employee(
                name="Anjali Menon",
                designation="Finance Analyst",
                salary=Decimal("42000"),
                department_id=departments[1].id,
                outlet_id=None,
                joining_date=date(2023, 6, 12),
            ),
            Employee(
                name="Vishnu Raj",
                designation="HR Executive",
                salary=Decimal("35000"),
                department_id=departments[2].id,
                outlet_id=None,
                joining_date=date(2024, 4, 8),
            ),
            Employee(
                name="Fathima Ali",
                designation="IT Support Engineer",
                salary=Decimal("38000"),
                department_id=departments[3].id,
                outlet_id=None,
                joining_date=date(2022, 11, 20),
            ),
            Employee(
                name="Nikhil Rao",
                designation="Operations Manager",
                salary=Decimal("50000"),
                department_id=departments[4].id,
                outlet_id=outlets[3].id,
                joining_date=date(2021, 5, 3),
            ),
            Employee(
                name="Devika S",
                designation="Sales Executive",
                salary=Decimal("27000"),
                department_id=departments[0].id,
                outlet_id=outlets[3].id,
                joining_date=date(2025, 2, 17),
            ),
        ]
        db.add_all(employees)
        db.flush()

        categories = [
            Category(name="Electronics"),
            Category(name="Accessories"),
            Category(name="Home Appliances"),
            Category(name="Office Equipment"),
        ]
        db.add_all(categories)
        db.flush()

        products = [
            Product(name="Laptop Pro 14", category_id=categories[0].id,
                    price=Decimal("65000"), cost_price=Decimal("55000")),
            Product(name="Laptop Air 13", category_id=categories[0].id,
                    price=Decimal("52000"), cost_price=Decimal("44000")),
            Product(name="Smartphone X", category_id=categories[0].id,
                    price=Decimal("28000"), cost_price=Decimal("22000")),
            Product(name="Smartphone Lite", category_id=categories[0].id,
                    price=Decimal("16000"), cost_price=Decimal("12500")),
            Product(name="Wireless Mouse", category_id=categories[1].id,
                    price=Decimal("850"), cost_price=Decimal("450")),
            Product(name="Mechanical Keyboard", category_id=categories[1].id,
                    price=Decimal("2500"), cost_price=Decimal("1600")),
            Product(name="USB-C Hub", category_id=categories[1].id,
                    price=Decimal("1800"), cost_price=Decimal("1100")),
            Product(name="Bluetooth Headphones", category_id=categories[1].id,
                    price=Decimal("3200"), cost_price=Decimal("2100")),
            Product(name="Air Conditioner", category_id=categories[2].id,
                    price=Decimal("38000"), cost_price=Decimal("32000")),
            Product(name="Refrigerator", category_id=categories[2].id,
                    price=Decimal("29000"), cost_price=Decimal("24000")),
            Product(name="Office Chair", category_id=categories[3].id,
                    price=Decimal("7500"), cost_price=Decimal("5200")),
            Product(name="Monitor 27 Inch", category_id=categories[3].id,
                    price=Decimal("14500"), cost_price=Decimal("11000")),
        ]
        db.add_all(products)
        db.flush()

        inventory_rows = []

        for outlet in outlets:
            for product in products:
                inventory_rows.append(
                    Inventory(
                        outlet_id=outlet.id,
                        product_id=product.id,
                        quantity=randomizer.randint(3, 100),
                        reorder_level=15,
                    )
                )

        db.add_all(inventory_rows)

        start_date = date(2025, 1, 1)
        end_date = date(2026, 12, 19)
        total_days = (end_date - start_date).days

        sales = []
        sale_items = []

        for number in range(1, 181):
            sale_day = start_date + timedelta(
                days=randomizer.randint(0, total_days)
            )

            outlet = randomizer.choice(outlets)

            employee_options = [
                employee for employee in employees
                if employee.outlet_id == outlet.id
            ]

            employee = (
                randomizer.choice(employee_options)
                if employee_options
                else None
            )

            sale = Sale(
                invoice_number=f"INV-{number:05d}",
                outlet_id=outlet.id,
                employee_id=employee.id if employee else None,
                sale_date=datetime.combine(
                    sale_day,
                    datetime.min.time()
                ) + timedelta(
                    hours=randomizer.randint(9, 19),
                    minutes=randomizer.randint(0, 59)
                ),
                status="completed",
            )

            sales.append(sale)

            for product in randomizer.sample(
                products,
                k=randomizer.randint(1, 3)
            ):
                quantity = randomizer.randint(1, 4)

                sale_items.append(
                    SaleItem(
                        sale=sale,
                        product_id=product.id,
                        quantity=quantity,
                        unit_price=product.price,
                        unit_cost=product.cost_price,
                    )
                )

        db.add_all(sales)
        db.add_all(sale_items)
        db.commit()

        print("DataPilot AI database initialized successfully!")
        print(f"Regions: {len(regions)}")
        print(f"Outlets: {len(outlets)}")
        print(f"Departments: {len(departments)}")
        print(f"Employees: {len(employees)}")
        print(f"Categories: {len(categories)}")
        print(f"Products: {len(products)}")
        print(f"Sales: {len(sales)}")
        print(f"Sale items: {len(sale_items)}")
        print(f"Inventory records: {len(inventory_rows)}")


if __name__ == "__main__":
    seed_database()
