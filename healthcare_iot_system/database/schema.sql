-- Healthcare IoT System Database Schema
-- MySQL Database

-- Create Database
CREATE DATABASE IF NOT EXISTS healthcare_iot;
USE healthcare_iot;

-- 1. Users Table (Base for all user types)
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    user_type ENUM('patient', 'hospital', 'pharmacy') NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_user_type (user_type),
    INDEX idx_email (email)
);

-- 2. Patients Table
CREATE TABLE patients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNIQUE NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    age INT,
    gender ENUM('M', 'F', 'Other'),
    phone VARCHAR(20),
    address VARCHAR(255),
    medical_history LONGTEXT,
    allergies TEXT,
    emergency_contact_name VARCHAR(100),
    emergency_contact_phone VARCHAR(20),
    device_connected BOOLEAN DEFAULT FALSE,
    device_id VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_phone (phone)
);

-- 3. Family Members Table
CREATE TABLE family_members (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    relationship VARCHAR(50),
    phone VARCHAR(20),
    email VARCHAR(120),
    notification_enabled BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    INDEX idx_patient_id (patient_id)
);

-- 4. Health Metrics (Real-time sensor data)
CREATE TABLE health_metrics (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    heart_rate INT,
    spo2 INT,
    ecg_data JSON,
    temperature DECIMAL(5, 2),
    motion_detected BOOLEAN,
    fall_detected BOOLEAN,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    INDEX idx_patient_id (patient_id),
    INDEX idx_timestamp (timestamp)
);

-- 5. Daily Health Summary (Aggregated daily data at 8pm)
CREATE TABLE daily_health_summary (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    summary_date DATE NOT NULL,
    avg_heart_rate INT,
    avg_spo2 INT,
    avg_temperature DECIMAL(5, 2),
    max_heart_rate INT,
    min_heart_rate INT,
    lifestyle_food TEXT,
    unusual_symptoms TEXT,
    diet TEXT,
    health_score INT,
    trend VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    UNIQUE KEY unique_patient_date (patient_id, summary_date),
    INDEX idx_patient_id (patient_id),
    INDEX idx_summary_date (summary_date)
);

-- 6. ML Predictions (Disease predictions)
CREATE TABLE ml_predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    disease_name VARCHAR(100),
    risk_percentage DECIMAL(5, 2),
    severity ENUM('low', 'medium', 'high', 'critical'),
    prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    details LONGTEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    INDEX idx_patient_id (patient_id),
    INDEX idx_severity (severity)
);

-- 7. Alerts (Emergency alerts and notifications)
CREATE TABLE alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    alert_type ENUM('emergency', 'warning', 'info') NOT NULL,
    message TEXT NOT NULL,
    is_acknowledged BOOLEAN DEFAULT FALSE,
    acknowledged_by INT,
    acknowledged_at TIMESTAMP,
    alert_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (acknowledged_by) REFERENCES users(id),
    INDEX idx_patient_id (patient_id),
    INDEX idx_alert_type (alert_type)
);

-- 8. Medicines/Prescriptions
CREATE TABLE prescriptions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    medicine_name VARCHAR(150) NOT NULL,
    dosage VARCHAR(100),
    frequency VARCHAR(100),
    duration VARCHAR(100),
    prescribed_by VARCHAR(150),
    prescribed_date DATE,
    description LONGTEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    INDEX idx_patient_id (patient_id)
);

-- 9. Hospital Information
CREATE TABLE hospitals (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNIQUE NOT NULL,
    hospital_name VARCHAR(150) NOT NULL,
    address VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    email VARCHAR(120),
    city VARCHAR(100),
    state VARCHAR(100),
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    ambulance_available BOOLEAN DEFAULT TRUE,
    website VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_city (city)
);

-- 10. Hospital Beds/Seats
CREATE TABLE hospital_beds (
    id INT AUTO_INCREMENT PRIMARY KEY,
    hospital_id INT NOT NULL,
    bed_type ENUM('general', 'semi_special', 'special', 'icu') NOT NULL,
    total_beds INT,
    available_beds INT,
    price_per_day DECIMAL(10, 2),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (hospital_id) REFERENCES hospitals(id) ON DELETE CASCADE,
    UNIQUE KEY unique_hospital_bed_type (hospital_id, bed_type)
);

-- 11. Doctors (Hospital Staff)
CREATE TABLE doctors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    hospital_id INT NOT NULL,
    name VARCHAR(150) NOT NULL,
    specialization VARCHAR(100),
    phone VARCHAR(20),
    email VARCHAR(120),
    consultation_fee DECIMAL(10, 2),
    treatment_fee DECIMAL(10, 2),
    operation_fee DECIMAL(10, 2),
    is_available BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (hospital_id) REFERENCES hospitals(id) ON DELETE CASCADE,
    INDEX idx_hospital_id (hospital_id)
);

-- 12. Hospital Appointments
CREATE TABLE hospital_appointments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    hospital_id INT NOT NULL,
    appointment_date DATETIME,
    status ENUM('scheduled', 'completed', 'cancelled') DEFAULT 'scheduled',
    notes TEXT,
    ambulance_requested BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES doctors(id),
    FOREIGN KEY (hospital_id) REFERENCES hospitals(id),
    INDEX idx_patient_id (patient_id),
    INDEX idx_appointment_date (appointment_date)
);

-- 13. Medical Reports/Lab Results
CREATE TABLE medical_reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    hospital_id INT,
    report_type VARCHAR(100),
    report_file LONGBLOB,
    report_date DATE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (hospital_id) REFERENCES hospitals(id),
    INDEX idx_patient_id (patient_id)
);

-- 14. Pharmacy Information
CREATE TABLE pharmacies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNIQUE NOT NULL,
    pharmacy_name VARCHAR(150) NOT NULL,
    address VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    email VARCHAR(120),
    city VARCHAR(100),
    state VARCHAR(100),
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    website VARCHAR(255),
    delivery_available BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_city (city)
);

-- 15. Medicine Inventory (Pharmacy)
CREATE TABLE medicine_inventory (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pharmacy_id INT NOT NULL,
    medicine_name VARCHAR(150) NOT NULL,
    generic_name VARCHAR(150),
    dosage VARCHAR(100),
    quantity INT,
    price DECIMAL(10, 2),
    manufacturer VARCHAR(150),
    expiry_date DATE,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (pharmacy_id) REFERENCES pharmacies(id) ON DELETE CASCADE,
    INDEX idx_pharmacy_id (pharmacy_id),
    INDEX idx_medicine_name (medicine_name)
);

-- 16. Blood Donation/Bank
CREATE TABLE blood_bank (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pharmacy_id INT NOT NULL,
    blood_type VARCHAR(10),
    units_available INT,
    collection_date DATE,
    expiry_date DATE,
    donor_name VARCHAR(150),
    donor_phone VARCHAR(20),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (pharmacy_id) REFERENCES pharmacies(id) ON DELETE CASCADE,
    INDEX idx_pharmacy_id (pharmacy_id),
    INDEX idx_blood_type (blood_type)
);

-- 17. Medicine Orders
CREATE TABLE medicine_orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    pharmacy_id INT NOT NULL,
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_price DECIMAL(10, 2),
    status ENUM('pending', 'confirmed', 'dispatched', 'delivered') DEFAULT 'pending',
    delivery_address VARCHAR(255),
    delivery_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (pharmacy_id) REFERENCES pharmacies(id) ON DELETE CASCADE,
    INDEX idx_patient_id (patient_id),
    INDEX idx_status (status)
);

-- 18. Medicine Order Items
CREATE TABLE medicine_order_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    medicine_id INT NOT NULL,
    quantity INT,
    price DECIMAL(10, 2),
    FOREIGN KEY (order_id) REFERENCES medicine_orders(id) ON DELETE CASCADE,
    FOREIGN KEY (medicine_id) REFERENCES medicine_inventory(id)
);

-- 19. Blood Requests
CREATE TABLE blood_requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    blood_type VARCHAR(10),
    units_needed INT,
    urgency ENUM('routine', 'urgent', 'emergency'),
    status ENUM('pending', 'fulfilled', 'cancelled') DEFAULT 'pending',
    request_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fulfilled_date DATE,
    fulfilled_by INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (fulfilled_by) REFERENCES pharmacies(id),
    INDEX idx_blood_type (blood_type),
    INDEX idx_status (status)
);

-- 20. Emergency Sessions
CREATE TABLE emergency_sessions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    alert_id INT,
    hospital_id INT,
    emergency_type VARCHAR(100),
    status ENUM('active', 'resolved', 'transferred') DEFAULT 'active',
    ambulance_dispatched BOOLEAN DEFAULT FALSE,
    ambulance_arrival_time DATETIME,
    hospital_arrival_time DATETIME,
    family_notified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    closed_at TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (alert_id) REFERENCES alerts(id),
    FOREIGN KEY (hospital_id) REFERENCES hospitals(id),
    INDEX idx_patient_id (patient_id),
    INDEX idx_status (status)
);

-- Create Indexes for performance
CREATE INDEX idx_daily_health_trend ON daily_health_summary(patient_id, summary_date);
CREATE INDEX idx_health_metrics_date ON health_metrics(patient_id, timestamp);
CREATE INDEX idx_prescription_active ON prescriptions(patient_id, is_active);
CREATE INDEX idx_appointment_status ON hospital_appointments(patient_id, status);
CREATE INDEX idx_blood_request_status ON blood_requests(blood_type, status);
