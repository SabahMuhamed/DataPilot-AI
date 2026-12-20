
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.entities import Outlet


def validate_outlet_id(db: Session, outlet_id: int | None):
    """
    Check whether an outlet exists before executing analytics.
    """

    if outlet_id is None:
        return None

    outlet = db.scalar(
        select(Outlet).where(Outlet.id == outlet_id)
    )

    if outlet is None:
        raise ValueError(f"Outlet ID {outlet_id} does not exist.")

    return outlet


def validate_date_range(start_date=None, end_date=None):
    if start_date and end_date and start_date > end_date:
        raise ValueError("Invalid date range.")

    return True
