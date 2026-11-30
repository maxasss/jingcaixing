-- 根据 attractions 表已有景点自动填充每周常规开放规则与示例特殊日期
-- 执行方式：docker compose exec -T mysql mysql -uroot -proot_change_me jingcaixing < database/seed_availability.sql
SET NAMES utf8mb4;
USE jingcaixing;

-- 先清空旧的每周规则，避免重复插入
DELETE FROM attraction_weekly_hours;

-- 为所有景点生成周一(1)到周日(7)的常规开放规则
INSERT INTO attraction_weekly_hours (attraction_id, weekday, opens_at, closes_at, is_closed)
SELECT
  a.attraction_id,
  w.weekday,
  CASE
    WHEN w.weekday = 1 AND a.opening_hours LIKE '%周一闭馆%' THEN NULL
    WHEN a.opening_hours LIKE '%全天%' THEN '00:00:00'
    ELSE '08:30:00'
  END AS opens_at,
  CASE
    WHEN w.weekday = 1 AND a.opening_hours LIKE '%周一闭馆%' THEN NULL
    WHEN a.opening_hours LIKE '%全天%' THEN '23:59:59'
    ELSE '17:30:00'
  END AS closes_at,
  CASE
    WHEN w.weekday = 1 AND a.opening_hours LIKE '%周一闭馆%' THEN TRUE
    ELSE FALSE
  END AS is_closed
FROM attractions a
CROSS JOIN (
  SELECT 1 AS weekday UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL
  SELECT 4 UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7
) w;

-- 示例特殊日期（如元旦正常开放/延时等，可按需增删）
INSERT IGNORE INTO attraction_calendar_exceptions (attraction_id, date, status, opens_at, closes_at, note)
SELECT attraction_id, '2027-01-01', 'open', '08:30:00', '17:00:00', '元旦假期正常开放'
FROM attractions
LIMIT 1;
