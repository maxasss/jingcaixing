from datetime import date, time
from typing import Literal

from pydantic import BaseModel

AvailabilityStatus = Literal["open", "partial", "closed", "unknown"]


class AttractionAvailabilityOut(BaseModel):
    attraction_id: int
    date: date
    status: AvailabilityStatus
    opening_time: time | None = None
    closing_time: time | None = None
    reason: str | None = None
    source: str | None = None
    checked_at: str | None = None
