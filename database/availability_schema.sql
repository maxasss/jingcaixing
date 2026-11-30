-- 为已有 MySQL 数据库补充景点开放日历表。
-- 在项目根目录执行：docker compose exec -T mysql mysql -ujcx_app -p jingcaixing < database/availability_schema.sql
USE jingcaixing;
CREATE TABLE IF NOT EXISTS attraction_weekly_hours (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, attraction_id INT UNSIGNED NOT NULL,
  weekday TINYINT UNSIGNED NOT NULL, opens_at TIME NULL, closes_at TIME NULL,
  is_closed BOOLEAN NOT NULL DEFAULT FALSE, effective_from DATE NULL, effective_to DATE NULL,
  CONSTRAINT fk_weekly_hours_attraction FOREIGN KEY (attraction_id) REFERENCES attractions(attraction_id) ON DELETE CASCADE,
  CONSTRAINT chk_weekday CHECK (weekday BETWEEN 1 AND 7),
  INDEX idx_weekly_hours_lookup (attraction_id, weekday, effective_from, effective_to)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS attraction_calendar_exceptions (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY, attraction_id INT UNSIGNED NOT NULL, date DATE NOT NULL,
  status ENUM('open','partial','closed','unknown') NOT NULL, opens_at TIME NULL, closes_at TIME NULL,
  note VARCHAR(255) NULL, source_url VARCHAR(500) NULL, last_verified_at DATETIME NULL,
  CONSTRAINT fk_calendar_exception_attraction FOREIGN KEY (attraction_id) REFERENCES attractions(attraction_id) ON DELETE CASCADE,
  UNIQUE KEY uq_calendar_exception (attraction_id, date), INDEX idx_calendar_exception_date (date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
