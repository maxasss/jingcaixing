from datetime import date

from sqlalchemy import and_, or_, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.availability import AttractionCalendarException, AttractionWeeklyHours
from app.schemas.availability import AttractionAvailabilityOut


class AvailabilityService:
    """Date-specific availability. Missing operational data is intentionally unknown."""

    def list(self, db: Session, attraction_ids: list[int], start_date: date, end_date: date) -> list[AttractionAvailabilityOut]:
        days = [date.fromordinal(value) for value in range(start_date.toordinal(), end_date.toordinal() + 1)]
        if not attraction_ids:
            return []
        try:
            exceptions = {
                (item.attraction_id, item.date): item
                for item in db.scalars(select(AttractionCalendarException).where(
                    AttractionCalendarException.attraction_id.in_(attraction_ids),
                    AttractionCalendarException.date.between(start_date, end_date),
                ))
            }
            weekly = list(db.scalars(select(AttractionWeeklyHours).where(
                AttractionWeeklyHours.attraction_id.in_(attraction_ids)
            )))
        except SQLAlchemyError:
            # Older databases may not have received the migration. Do not infer availability.
            return [self._unknown(attraction_id, day) for attraction_id in attraction_ids for day in days]

        result: list[AttractionAvailabilityOut] = []
        for attraction_id in attraction_ids:
            for day in days:
                exception = exceptions.get((attraction_id, day))
                if exception:
                    result.append(AttractionAvailabilityOut(
                        attraction_id=attraction_id, date=day, status=exception.status,
                        opening_time=exception.opens_at, closing_time=exception.closes_at,
                        reason=exception.note, source=exception.source_url,
                        checked_at=exception.last_verified_at.isoformat() if exception.last_verified_at else None,
                    ))
                    continue
                rule = next((item for item in weekly if item.attraction_id == attraction_id and item.weekday == day.isoweekday() and self._effective(item, day)), None)
                if rule is None:
                    result.append(self._unknown(attraction_id, day))
                elif rule.is_closed:
                    result.append(AttractionAvailabilityOut(attraction_id=attraction_id, date=day, status="closed", reason="常规闭馆", source="景点每周开放规则"))
                else:
                    result.append(AttractionAvailabilityOut(attraction_id=attraction_id, date=day, status="open", opening_time=rule.opens_at, closing_time=rule.closes_at, source="景点每周开放规则"))
        return result

    @staticmethod
    def _effective(rule: AttractionWeeklyHours, day: date) -> bool:
        return (rule.effective_from is None or rule.effective_from <= day) and (rule.effective_to is None or rule.effective_to >= day)

    @staticmethod
    def _unknown(attraction_id: int, day: date) -> AttractionAvailabilityOut:
        return AttractionAvailabilityOut(attraction_id=attraction_id, date=day, status="unknown", reason="暂无可核验的开放日资料")
