-- ============================================================
-- RAILWAY PORTER BOOKING SYSTEM - DATABASE SCHEMA v4
-- ============================================================
-- Run: mysql -u root -p < schema.sql
-- ============================================================

DROP DATABASE IF EXISTS railway_porter_system;
CREATE DATABASE railway_porter_system;
USE railway_porter_system;

-- ============================================================
-- users
-- ============================================================
CREATE TABLE users (
    user_id    INT PRIMARY KEY AUTO_INCREMENT,
    username   VARCHAR(50) UNIQUE NOT NULL,
    password   VARCHAR(255) NOT NULL,
    full_name  VARCHAR(100) NOT NULL,
    phone      VARCHAR(15),
    role       ENUM('passenger','porter','admin') NOT NULL,
    status     ENUM('active','inactive','suspended') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL,
    INDEX idx_role   (role),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- stations  (num_platforms & num_gates drive dropdowns)
-- ============================================================
CREATE TABLE stations (
    station_id     INT PRIMARY KEY AUTO_INCREMENT,
    station_name   VARCHAR(100) UNIQUE NOT NULL,
    city           VARCHAR(100) NOT NULL,
    num_platforms  INT NOT NULL DEFAULT 5,
    num_gates      INT NOT NULL DEFAULT 3
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- bookings
-- porter_id / porter_price are NULL until passenger accepts a proposal.
-- Status flow:
--   pending  → (porters propose) → price_proposed
--   price_proposed → accepted  (passenger picks one proposal)
--   price_proposed → pending   (passenger rejects all / waits)
--   accepted  → in_progress → completed
--   any       → cancelled
-- ============================================================
CREATE TABLE bookings (
    booking_id   INT PRIMARY KEY AUTO_INCREMENT,
    passenger_id INT NOT NULL,
    porter_id    INT NULL,
    station_id   INT NOT NULL,
    train_number VARCHAR(20) NOT NULL,
    num_bags     INT NOT NULL,
    booking_type ENUM('platform','gate') NOT NULL DEFAULT 'platform',
    pickup_ref   INT NOT NULL,
    status       ENUM('pending','price_proposed','accepted','in_progress','completed','cancelled')
                 DEFAULT 'pending',
    porter_price DECIMAL(10,2) NULL,
    booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP NULL,
    FOREIGN KEY (passenger_id) REFERENCES users(user_id)       ON DELETE CASCADE,
    FOREIGN KEY (porter_id)    REFERENCES users(user_id)       ON DELETE SET NULL,
    FOREIGN KEY (station_id)   REFERENCES stations(station_id) ON DELETE RESTRICT,
    INDEX idx_passenger (passenger_id),
    INDEX idx_porter    (porter_id),
    INDEX idx_status    (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- price_proposals
-- Any porter can submit a proposal for a booking while it is
-- still 'pending' OR 'price_proposed'.
-- One row per (booking, porter).  Passenger sees them all and
-- picks one → that porter wins, others are auto-rejected.
-- ============================================================
CREATE TABLE price_proposals (
    proposal_id INT PRIMARY KEY AUTO_INCREMENT,
    booking_id  INT NOT NULL,
    porter_id   INT NOT NULL,
    price       DECIMAL(10,2) NOT NULL,
    status      ENUM('pending','accepted','rejected') DEFAULT 'pending',
    proposed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (booking_id) REFERENCES bookings(booking_id) ON DELETE CASCADE,
    FOREIGN KEY (porter_id)  REFERENCES users(user_id)       ON DELETE CASCADE,
    UNIQUE KEY uq_booking_porter (booking_id, porter_id),
    INDEX idx_booking (booking_id),
    INDEX idx_porter  (porter_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- SAMPLE DATA
-- ============================================================
INSERT INTO users (username, password, full_name, phone, role) VALUES
('admin',      'admin123', 'System Administrator', '9999999999', 'admin'),
('passenger1', 'pass123',  'Rajesh Kumar',          '9876543210', 'passenger'),
('passenger2', 'pass123',  'Priya Sharma',           '9876543211', 'passenger'),
('porter1',    'port123',  'Ramesh Singh',            '9876543220', 'porter'),
('porter2',    'port123',  'Suresh Yadav',            '9876543221', 'porter');

INSERT INTO stations (station_name, city, num_platforms, num_gates) VALUES
('New Delhi Railway Station', 'New Delhi', 16, 6),
('Mumbai Central',            'Mumbai',    10, 4),
('Chennai Central',           'Chennai',   12, 5),
('Howrah Junction',           'Kolkata',   15, 7),
('Bangalore City Junction',   'Bangalore', 10, 4);

-- One open booking with two competing proposals
INSERT INTO bookings
    (passenger_id, station_id, train_number, num_bags, booking_type, pickup_ref, status)
VALUES
(2, 1, '12301', 3, 'platform', 5, 'price_proposed'),
(3, 2, '12951', 2, 'gate',     2, 'pending'),
(2, 1, '12621', 4, 'platform', 8, 'in_progress'),
(3, 3, '12163', 1, 'gate',     1, 'completed');

-- porter1 and porter2 both proposed on booking 1
INSERT INTO price_proposals (booking_id, porter_id, price, status) VALUES
(1, 4, 180.00, 'pending'),
(1, 5, 160.00, 'pending');

-- booking 3 already accepted by porter1
UPDATE bookings SET porter_id=4, porter_price=200.00 WHERE booking_id=3;
-- booking 4 completed by porter1
UPDATE bookings SET porter_id=4, porter_price=80.00  WHERE booking_id=4;

SELECT 'Schema v4 ready' AS Result;