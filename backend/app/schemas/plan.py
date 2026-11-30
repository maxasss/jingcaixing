from datetime import date
from typing import Literal
from pydantic import BaseModel, Field, model_validator
Interest = Literal["历史人文", "自然风光", "美食探店"]
Pace = Literal["轻松", "适中", "紧凑"]
class PlanRequest(BaseModel):
    days: int = Field(default=3, ge=1, le=7)
    start_date: date | None = None
    end_date: date | None = None
    interests: list[Interest] = Field(min_length=1)
    pace: Pace

    @model_validator(mode="after")
    def validate_date_range(self):
        if (self.start_date is None) != (self.end_date is None):
            raise ValueError("需同时提供起止日期")
        if self.start_date and self.end_date:
            if self.end_date < self.start_date:
                raise ValueError("结束日期不能早于开始日期")
            self.days = (self.end_date - self.start_date).days + 1
            if not 1 <= self.days <= 7:
                raise ValueError("出行日期需为连续 1–7 天")
        return self
class PlanItem(BaseModel): attraction_id: int; order: int
class DayPlan(BaseModel): day: int; attractions: list[PlanItem]
class Itinerary(BaseModel):
    days: int; interests: list[Interest]; pace: Pace; daily_plans: list[DayPlan]
    start_date: date | None = None
    end_date: date | None = None
class EditPlanRequest(BaseModel):
    itinerary: Itinerary; day: int = Field(ge=1, le=7); attraction_id: int = Field(gt=0)
