SET NAMES utf8mb4;
CREATE DATABASE IF NOT EXISTS jingcaixing DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE jingcaixing;
CREATE TABLE IF NOT EXISTS attractions (
  attraction_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  category ENUM('历史人文','自然风光','美食探店') NOT NULL,
  description TEXT NOT NULL,
  duration INT UNSIGNED NOT NULL,
  opening_hours VARCHAR(100) NOT NULL,
  latitude DECIMAL(10,7) NOT NULL,
  longitude DECIMAL(10,7) NOT NULL,
  image_path VARCHAR(255) DEFAULT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_attractions_category (category), INDEX idx_attractions_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 景点常规开放规则。weekday 使用 ISO 周序号：1=周一，7=周日。
CREATE TABLE IF NOT EXISTS attraction_weekly_hours (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  attraction_id INT UNSIGNED NOT NULL,
  weekday TINYINT UNSIGNED NOT NULL,
  opens_at TIME NULL,
  closes_at TIME NULL,
  is_closed BOOLEAN NOT NULL DEFAULT FALSE,
  effective_from DATE NULL,
  effective_to DATE NULL,
  CONSTRAINT fk_weekly_hours_attraction FOREIGN KEY (attraction_id) REFERENCES attractions(attraction_id) ON DELETE CASCADE,
  CONSTRAINT chk_weekday CHECK (weekday BETWEEN 1 AND 7),
  INDEX idx_weekly_hours_lookup (attraction_id, weekday, effective_from, effective_to)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 临时闭馆、部分开放等覆盖常规规则。没有记录不能推断为开放。
CREATE TABLE IF NOT EXISTS attraction_calendar_exceptions (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  attraction_id INT UNSIGNED NOT NULL,
  date DATE NOT NULL,
  status ENUM('open','partial','closed','unknown') NOT NULL,
  opens_at TIME NULL,
  closes_at TIME NULL,
  note VARCHAR(255) NULL,
  source_url VARCHAR(500) NULL,
  last_verified_at DATETIME NULL,
  CONSTRAINT fk_calendar_exception_attraction FOREIGN KEY (attraction_id) REFERENCES attractions(attraction_id) ON DELETE CASCADE,
  UNIQUE KEY uq_calendar_exception (attraction_id, date),
  INDEX idx_calendar_exception_date (date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
