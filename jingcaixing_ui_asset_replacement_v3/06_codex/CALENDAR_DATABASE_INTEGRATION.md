# 日历 × 景点数据库：接入规则（不是静态截图）

## 前端
- 使用**日期范围选择器**替换原来 1–7 天的数字按钮，采用当地日期 `YYYY-MM-DD` 字符串，不要使用 `new Date('YYYY-MM-DD')` 后按 UTC 日期拼接导致时区偏移。
- 选择起止日期，按**含首尾**自然日计算天数；1~7 天，未开始于结束日后，不能选择过去日期（按业务设置）。
- 日历视图应能区分：正常开放 `open`、部分/条件限制 `partial`、关闭 `closed`、未知待确认 `unknown`。
- **状态属于某个景点在某个日期的状态**；不能仅凭单一日期给所有景点统一打绿点。聚合日历点时，标注它是“已选候选景点集合中的总体统计”，并显示如“8/12 家可游览”。
- 每次改日期/兴趣/节奏，重新请求匹配，避免沿用旧行程结果。

## 数据库
- 现有 Attraction 可能有 `opening_hours` 文字字段；它不足以表达法定节假日、临时停业、预约日期限制。
- 在兼容既有表结构的前提下，推荐 `attraction_weekly_hours(attraction_id, weekday, opens_at, closes_at, is_closed, effective_from, effective_to)`。
- 推荐 `attraction_calendar_exceptions(attraction_id, date, status, opens_at, closes_at, note, source_url, last_verified_at)`。
- 如果没有上述数据，返回 `unknown` 而**不是默认 open**；不要自行编造景点开放日或者实时预约余量。
- 可定义 `GET /api/attractions/availability?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD&ids=...`。示例响应字段：`attraction_id`, `date`, `status`, `opening_time`, `closing_time`, `reason`, `source`, `checked_at`。
- 行程规划服务必须以 `date + attraction_id` 对逐日检查，闭馆日期不能安排；未知状态要在结果中提示需要核实。
- 外部地图、海报导出使用同一版本的行程对象，避免前后数据不一致。

## Mockup 真实性
- 设计稿中的“2026年5月”与景点开放绿点**仅为视觉展示，不是数据库查询结果**，不要写死进生产页面。
- `open` 表示开放规则匹配，不等同于“当日有预约名额”；预约和限流需要独立来源。
