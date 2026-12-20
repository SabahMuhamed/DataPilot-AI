
from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, Field, model_validator


class DateRangeRequest(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None

    @model_validator(mode="after")
    def validate_date_range(self):
        if self.start_date and self.end_date:
            if self.start_date > self.end_date:
                raise ValueError("start_date cannot be after end_date")
        return self


class SalesRequest(DateRangeRequest):
    outlet_id: Optional[int] = Field(default=None, gt=0)


class ProductRequest(SalesRequest):
    limit: int = Field(default=10, ge=1, le=100)
    sort_by: Literal["revenue", "quantity", "profit"] = "revenue"


class InventoryRequest(BaseModel):
    outlet_id: Optional[int] = Field(default=None, gt=0)


class EmployeeDirectoryRequest(BaseModel):
    outlet_id: Optional[int] = Field(default=None, gt=0)
    city: Optional[str] = Field(default=None, max_length=100)
    department: Optional[str] = Field(default=None, max_length=100)
    employee_name: Optional[str] = Field(default=None, max_length=150)
    limit: int = Field(default=50, ge=1, le=100)


class EmptyRequest(BaseModel):
    pass
