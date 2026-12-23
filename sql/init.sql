CREATE DATABASE IF NOT EXISTS elderly_care DEFAULT CHARSET utf8mb4;
USE elderly_care;

CREATE TABLE sys_user (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  username VARCHAR(50) NOT NULL UNIQUE,
  password VARCHAR(100) NOT NULL,
  role ENUM('ELDER','FAMILY','SOCIAL_WORKER','ADMIN') NOT NULL,
  phone VARCHAR(20),
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE elder_profile (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  user_id BIGINT NOT NULL,
  name VARCHAR(50), age INT, gender VARCHAR(10),
  address VARCHAR(200), family_user_id BIGINT,
  health_summary VARCHAR(500),
  FOREIGN KEY (user_id) REFERENCES sys_user(id),
  INDEX idx_family (family_user_id)
);

CREATE TABLE medication_record (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  elder_id BIGINT NOT NULL,
  drug_name VARCHAR(100), dosage VARCHAR(50),
  take_time VARCHAR(50), remark VARCHAR(200),
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (elder_id) REFERENCES elder_profile(id)
);

CREATE TABLE help_request (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  elder_id BIGINT NOT NULL,
  demand_type VARCHAR(50), description VARCHAR(500),
  address VARCHAR(200), expect_time DATETIME,
  status ENUM('PENDING','ASSIGNED','DONE','CLOSED') DEFAULT 'PENDING',
  worker_id BIGINT, created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (elder_id) REFERENCES elder_profile(id),
  INDEX idx_status (status)
);