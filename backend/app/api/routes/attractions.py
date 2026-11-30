from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.exceptions import BusinessError
from app.repositories.attraction_repo import AttractionRepository
from app.schemas.common import ApiResponse
from app.schemas.attraction import AttractionOut
from app.schemas.availability import AttractionAvailabilityOut
from app.services.availability_service import AvailabilityService
router = APIRouter(prefix="/attractions", tags=["attractions"])
repo = AttractionRepository()
availability_service = AvailabilityService()
@router.get("", response_model=ApiResponse[list[AttractionOut]])
def list_attractions(category: str | None = None, keyword: str | None = Query(default=None), db: Session = Depends(get_db)):
    return ApiResponse(data=repo.list(db, category, keyword))
@router.get("/availability", response_model=ApiResponse[list[AttractionAvailabilityOut]])
def get_availability(
    start_date: str, end_date: str, ids: str | None = None, db: Session = Depends(get_db)
):
    from datetime import date
    try:
        start, end = date.fromisoformat(start_date), date.fromisoformat(end_date)
    except ValueError as exc:
        raise BusinessError("INVALID_DATE_RANGE", "日期格式应为 YYYY-MM-DD", 422) from exc
    if end < start or (end - start).days > 6:
        raise BusinessError("INVALID_DATE_RANGE", "出行日期需为连续 1–7 天", 422)
    attraction_ids = [int(item) for item in ids.split(",") if item.strip()] if ids else [item.attraction_id for item in repo.list(db)]
    return ApiResponse(data=availability_service.list(db, attraction_ids, start, end))
@router.get("/{attraction_id}", response_model=ApiResponse[AttractionOut])
def get_attraction(attraction_id: int, db: Session = Depends(get_db)):
    attraction = repo.get(db, attraction_id)
    if not attraction: raise BusinessError("ATTRACTION_NOT_FOUND", "景点不存在", 404)
    return ApiResponse(data=attraction)
