# Healthcare IoT System - Deployment & Setup Guide

## Project Overview

**Lisafe** - A comprehensive healthcare IoT system designed to save lives through intelligent health monitoring, data analysis, and emergency management.

### Key Features:
- ✅ Real-time health data collection from IoT devices (Heart Rate, SpO2, ECG, Temperature, Fall Detection)
- ✅ ML-powered health risk assessment and disease prediction
- ✅ Three specialized interfaces: Patient, Hospital, Pharmacy/Blood Bank
- ✅ Emergency alert system with family notifications
- ✅ End-to-end encrypted database
- ✅ JWT-based authentication
- ✅ RESTful FastAPI backend
- ✅ Responsive HTML/CSS/JavaScript frontend

---

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   IoT Devices                           │
│    (Smartwatch, BP Monitor, ECG, Motion Sensors)        │
└──────────────────┬──────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────┐
│              FastAPI Backend (Port 8000)                │
│  ├─ Authentication (JWT)                               │
│  ├─ Patient Routes                                      │
│  ├─ Hospital Routes                                     │
│  ├─ Pharmacy Routes                                     │
│  ├─ IoT Data Collection                                 │
│  └─ ML Model Integration                                │
└──────────────────┬──────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────┐
│         MySQL Database (Encrypted)                      │
│  ├─ Users & Profiles                                    │
│  ├─ Health Metrics                                      │
│  ├─ Hospital Information                                │
│  ├─ Pharmacy Inventory                                  │
│  └─ Emergency Records                                   │
└─────────────────────────────────────────────────────────┘
                   │
        ┌──────────┼──────────┐
        ▼          ▼          ▼
    ┌────────┐ ┌────────┐ ┌────────┐
    │Patient │ │Hospital│ │Pharmacy│
    │Portal  │ │Portal  │ │Portal  │
    └────────┘ └────────┘ └────────┘
    (Port 5001)(Port 5002)(Port 5003)
```

---

## Prerequisites

- **Python 3.8+**
- **MySQL 5.7+** (or MariaDB 10.3+)
- **Node.js 14+** (optional, for advanced frontend features)
- **Git**
- **pip** (Python package manager)
- **Postman** (for API testing)

---

## Installation & Setup

### Step 1: Clone/Setup Project

```bash
# Navigate to project directory
cd c:\Users\Deepak Gowda A\OneDrive\Lisafe

# Verify directory structure
dir
```

### Step 2: Setup Database

#### 2.1 Start MySQL Server

```bash
# On Windows (if using MySQL)
net start MySQL80

# Or if using XAMPP/WAMP, start from control panel
```

#### 2.2 Create Database

```bash
mysql -u root -p

# Then execute:
CREATE DATABASE healthcare_iot;
USE healthcare_iot;
```

#### 2.3 Import Schema

```bash
# The SQL schema will be generated during first backend run
# Or manually run:
mysql -u root -p healthcare_iot < database/schema.sql
```

### Step 3: Setup Backend (FastAPI)

```bash
# Navigate to backend directory
cd healthcare_iot_system/backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
copy .env.example .env

# Edit .env with your database credentials
# DB_HOST=localhost
# DB_USER=root
# DB_PASSWORD=your_password
# DB_NAME=healthcare_iot
# SECRET_KEY=your-secret-key-min-32-chars
# ENCRYPTION_KEY=your-encryption-key-32-chars
```

### Step 4: Initialize Database Tables

```bash
# Run from backend directory
python -m app.database

# Or use this script:
python scripts/init_db.py
```

### Step 5: Setup Frontend (Patient Portal)

```bash
cd ../../healthcare_iot_system/frontend/patient

# If using Flask (recommended):
# Install Flask
pip install flask

# Create __init__.py and app.py in root directory
# Run Flask app
python app.py

# Frontend will be available at http://localhost:5001
```

### Step 6: Setup Hospital & Pharmacy Portals

Repeat Step 5 for:
- `healthcare_iot_system/frontend/hospital` (Port 5002)
- `healthcare_iot_system/frontend/pharmacy` (Port 5003)

---

## Running the Application

### Terminal 1 - Backend Server

```bash
cd healthcare_iot_system/backend

# Activate virtual environment
venv\Scripts\activate

# Run FastAPI
python -m app.main

# Server runs at http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Terminal 2 - Patient Portal

```bash
cd healthcare_iot_system/frontend/patient

# Run Flask
python app.py

# Accessible at http://localhost:5001
```

### Terminal 3 - Hospital Portal

```bash
cd healthcare_iot_system/frontend/hospital

# Run Flask
python app.py

# Accessible at http://localhost:5002
```

### Terminal 4 - Pharmacy Portal

```bash
cd healthcare_iot_system/frontend/pharmacy

# Run Flask
python app.py

# Accessible at http://localhost:5003
```

---

## API Documentation

### Authentication Endpoints

#### Register User
```
POST /api/auth/register
Body:
{
    "email": "user@example.com",
    "password": "password123",
    "user_type": "patient|hospital|pharmacy",
    "name": "Full Name"
}
```

#### Login
```
POST /api/auth/login
Body:
{
    "email": "user@example.com",
    "password": "password123"
}
Response:
{
    "access_token": "jwt_token_here",
    "user_type": "patient"
}
```

### Patient Endpoints

#### Submit Health Metrics
```
POST /api/patient/health-metrics
Headers: Authorization: Bearer {token}
Body:
{
    "heart_rate": 72,
    "spo2": 98,
    "temperature": 37.2,
    "device_id": "device123"
}
```

#### Get Health Predictions
```
GET /api/patient/predictions
Headers: Authorization: Bearer {token}
Response:
{
    "health_score": 85,
    "risk_level": "low",
    "predictions": ["All metrics normal"],
    "alerts": []
}
```

### Hospital Endpoints

#### Register Hospital
```
POST /api/hospital/register
Body:
{
    "name": "City Hospital",
    "address": "123 Main St",
    "city": "New York",
    "phone": "555-1234"
}
```

#### Update Bed Status
```
PUT /api/hospital/beds
Body:
{
    "bed_type": "icu",
    "available": 5,
    "total": 10,
    "price_per_day": 5000
}
```

### Pharmacy Endpoints

#### Add Medicine
```
POST /api/pharmacy/medicines
Body:
{
    "name": "Aspirin",
    "dosage": "500mg",
    "quantity": 100,
    "price": 5.99,
    "expiry_date": "2025-12-31"
}
```

#### Update Blood Inventory
```
PUT /api/pharmacy/blood-inventory/{blood_type}
Body:
{
    "units": 20
}
```

---

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    user_type ENUM('patient', 'hospital', 'pharmacy') NOT NULL,
    name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Health Metrics Table
```sql
CREATE TABLE health_metrics (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    heart_rate INT,
    spo2 INT,
    temperature DECIMAL(5,2),
    device_id VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

### Hospitals Table
```sql
CREATE TABLE hospitals (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    name VARCHAR(200) NOT NULL,
    address TEXT,
    city VARCHAR(100),
    phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

---

## IoT Device Integration

### Connecting a Smartwatch/Device

1. **Register Device:**
```bash
curl -X POST http://localhost:8000/api/iot/register-device \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "smartwatch_001",
    "device_type": "smartwatch",
    "manufacturer": "Fitbit"
  }'
```

2. **Send Health Data:**
```bash
curl -X POST http://localhost:8000/api/iot/data \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "smartwatch_001",
    "heart_rate": 75,
    "spo2": 98,
    "temperature": 37.1,
    "timestamp": "2024-05-05T10:30:00Z"
  }'
```

### Prototype with Python (Simulate Device)

Create `simulate_device.py`:

```python
import requests
import random
import time
from datetime import datetime

API_URL = "http://localhost:8000/api/iot/data"
TOKEN = "your_jwt_token"

headers = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

device_id = "simulated_device_001"

while True:
    data = {
        "device_id": device_id,
        "heart_rate": random.randint(60, 100),
        "spo2": random.randint(95, 100),
        "temperature": round(36.5 + random.uniform(-0.5, 1), 1),
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }
    
    response = requests.post(API_URL, json=data, headers=headers)
    print(f"Sent: {data}")
    print(f"Response: {response.status_code}")
    
    time.sleep(30)  # Send data every 30 seconds

# Run with:
# python simulate_device.py
```

---

## ML Model Integration

### Using Pre-trained Model

```python
# In backend utils/ml_model.py
import joblib
import numpy as np

# Load pre-trained model
model = joblib.load('models/health_risk_model.pkl')

def predict_health_risk(heart_rate, spo2, temperature):
    # Prepare features
    features = np.array([[heart_rate, spo2, temperature]])
    
    # Predict
    risk_score = model.predict(features)[0]
    
    if risk_score > 0.7:
        return "High Risk"
    elif risk_score > 0.4:
        return "Medium Risk"
    else:
        return "Low Risk"
```

### Train Your Own Model

```python
# ml_model/train.py
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib

# Load training data
df = pd.read_csv('health_data.csv')

# Features and target
X = df[['heart_rate', 'spo2', 'temperature']]
y = df['health_status']  # 0=healthy, 1=unhealthy

# Train model
model = RandomForestClassifier(n_estimators=100)
model.fit(X, y)

# Save model
joblib.dump(model, 'models/health_risk_model.pkl')
```

---

## Security Best Practices

### Environment Variables
```
# .env file (NEVER commit to git!)
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=strong_password_here
DB_NAME=healthcare_iot
SECRET_KEY=your-256-bit-secret-key-minimum
ENCRYPTION_KEY=your-32-character-encryption-key!!
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### Database Encryption
```python
# In backend/app/utils/encryption.py
from cryptography.fernet import Fernet

def encrypt_data(data, key):
    cipher = Fernet(key)
    return cipher.encrypt(data.encode())

def decrypt_data(encrypted_data, key):
    cipher = Fernet(key)
    return cipher.decrypt(encrypted_data).decode()
```

### CORS Configuration
```python
# In backend/app/main.py
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5001", "http://localhost:5002", "http://localhost:5003"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## Troubleshooting

### Issue: Database Connection Error

**Solution:**
```bash
# Check MySQL is running
mysql -u root -p

# If failed, start MySQL
net start MySQL80

# Verify .env credentials
type .env
```

### Issue: Port Already in Use

**Solution:**
```bash
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process
taskkill /PID {process_id} /F

# Or use different port in config
```

### Issue: JWT Token Expired

**Solution:**
```javascript
// In frontend JavaScript
const token = localStorage.getItem('token');
if (!token) {
    window.location.href = '/login';
}
```

---

## Deployment to Cloud

### Option 1: Heroku

```bash
# Install Heroku CLI
# heroku login
# heroku create lisafe-app

# Create Procfile
echo "web: uvicorn app.main:app --host 0.0.0.0 --port $PORT" > Procfile

# Deploy
git push heroku main
```

### Option 2: AWS EC2

```bash
# SSH into instance
ssh -i key.pem ubuntu@instance-ip

# Install Python & dependencies
sudo apt update
sudo apt install python3-pip mysql-server

# Clone repository
git clone <repo-url>
cd Lisafe

# Run in background with PM2
npm install -g pm2
pm2 start "python -m app.main"
```

### Option 3: Docker

Create `Dockerfile`:
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t lisafe .
docker run -p 8000:8000 lisafe
```

---

## Support & Contribution

For issues, feature requests, or contributions:
1. Create an issue on GitHub
2. Fork and create a pull request
3. Follow coding standards

---

## License

This project is licensed under MIT License - see LICENSE file for details.

---

## Contact

- **Project Lead**: Deepak Gowda A
- **Email**: deepak@lisafe.health
- **Slack**: #lisafe-dev

---

**Last Updated**: May 5, 2026
**Version**: 1.0.0
