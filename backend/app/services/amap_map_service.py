"""High AMap Web Service adapter. The key is server-only configuration."""
from datetime import datetime, timezone
from math import atan2, cos, radians, sin, sqrt

import httpx

from app.core.config import Settings
from app.core.exceptions import BusinessError
from app.models.attraction import Attraction
from app.schemas.route import RouteQuery, RouteResult, RouteSegment


class AMapMapService:
    # v3 responses include both distance and duration, which are required by
    # the route-text UI. The configured Web Service key works for this API.
    base_url = "https://restapi.amap.com/v3/direction"

    def __init__(self, settings: Settings):
        if not settings.amap_web_service_key:
            raise BusinessError("AMAP_NOT_CONFIGURED", "未配置高德 Web 服务 API Key", 503)
        self.key = settings.amap_web_service_key

    def query(self, request: RouteQuery, attractions: dict[int, Attraction]) -> RouteResult:
        missing = [item for item in request.attraction_ids if item not in attractions]
        if missing:
            raise BusinessError("ATTRACTION_NOT_FOUND", "路线中存在无效景点", 404)
        pairs = list(zip(request.attraction_ids, request.attraction_ids[1:]))
        segments = []
        for idx, (start_id, end_id) in enumerate(pairs):
            start, end = attractions[start_id], attractions[end_id]
            mode = (
                request.segment_modes[idx]
                if request.segment_modes and idx < len(request.segment_modes)
                else self._recommend_mode(start, end)
            )
            segments.append(self._query_segment(start, end, mode))
        return RouteResult(provider="amap", segments=segments, query_time=datetime.now(timezone.utc).isoformat())

    @staticmethod
    def _recommend_mode(start: Attraction, end: Attraction) -> str:
        r = 6371000
        lat1, lon1, lat2, lon2 = map(radians, [float(start.latitude), float(start.longitude), float(end.latitude), float(end.longitude)])
        dlat, dlon = lat2 - lat1, lon2 - lon1
        a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
        distance = 2 * r * atan2(sqrt(a), sqrt(1 - a))
        if distance <= 1200:
            return "walking"
        return "transit" if distance <= 10000 else "driving"

    def _query_segment(self, start: Attraction, end: Attraction, mode: str) -> RouteSegment:
        params = {
            "key": self.key,
            "origin": f"{float(start.longitude):.6f},{float(start.latitude):.6f}",
            "destination": f"{float(end.longitude):.6f},{float(end.latitude):.6f}",
        }
        if mode == "driving":
            params["strategy"] = 4  # avoid congestion
        elif mode == "transit":
            params["city"] = "北京"
        endpoint = f"{self.base_url}/transit/integrated" if mode == "transit" else f"{self.base_url}/{mode}"
        try:
            response = httpx.get(endpoint, params=params, timeout=10)
            response.raise_for_status()
            body = response.json()
            if str(body.get("status")) != "1":
                raise ValueError(body.get("info", "高德未返回可用路线"))
            if mode == "transit":
                transits = body.get("route", {}).get("transits") or []
                if not transits:
                    raise ValueError("高德未返回可用公交路线")
                transit = transits[0]
                distance = int(float(transit.get("distance") or body.get("route", {}).get("distance") or 0))
                walking_distance = int(float(transit.get("walking_distance") or 0))
                traffic = f"公共交通路线：公交/地铁方案，其中步行约 {walking_distance} 米。"
                return RouteSegment(start_id=start.attraction_id, end_id=end.attraction_id, distance_meters=distance, estimated_minutes=max(1, round(float(transit["duration"]) / 60)), traffic_info=traffic, travel_mode=mode)
            if not body.get("route", {}).get("paths"):
                raise ValueError(body.get("info", "高德未返回可用路线"))
            path = body["route"]["paths"][0]
            traffic_lights = path.get("traffic_lights")
            traffic = f"高德实时路线：已采用躲避拥堵策略，途经约 {traffic_lights} 个红绿灯。" if mode == "driving" else "步行路线：高德未提供实时拥堵状态。"
            return RouteSegment(start_id=start.attraction_id, end_id=end.attraction_id, distance_meters=int(float(path["distance"])), estimated_minutes=max(1, round(float(path["duration"]) / 60)), traffic_info=traffic, travel_mode=mode)
        except (httpx.HTTPError, KeyError, TypeError, ValueError) as exc:
            raise BusinessError("AMAP_ROUTE_FAILED", "高德路线服务暂时不可用，请稍后重试", 502) from exc
