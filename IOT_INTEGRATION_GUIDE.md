# 🎓 IoT Integration Complete Guide - College Project (100% FREE)

## 📋 TABLE OF CONTENTS
1. [Quick Start (5 minutes)](#quick-start)
2. [Device Integration Methods](#integration-methods)
3. [Free Hosting Platforms](#free-hosting)
4. [Step-by-Step Setup](#step-by-step)
5. [Real Device Integration](#real-devices)

---

## 🚀 QUICK START (5 minutes)

### Step 1: Start Backend
```bash
cd healthcare_iot_system/backend
python -m app.main
# Should show: Application startup complete
```

### Step 2: Run Device Simulator
```bash
cd ..
python device_simulator.py --mode normal --interval 15
# Will send data every 15 seconds
```

### Step 3: View in Frontend
```bash
# Open browser: http://localhost:5001
# Login with test credentials
# Dashboard will show live data!
```

**That's it! You have working IoT integration in 5 minutes.**

---

## 🔌 IoT INTEGRATION METHODS

### METHOD 1: Device Simulator (Best for College) ⭐⭐⭐

**Pros:**
- ✅ No hardware needed
- ✅ Perfect for demonstrations
- ✅ Easy testing
- ✅ Works offline
- ✅ Can simulate emergencies

**How to use:**
```bash
# Normal operation (data every 30 seconds)
python device_simulator.py

# Faster testing (data every 5 seconds)
python device_simulator.py --interval 5

# Emergency test
python device_simulator.py --mode emergency

# Multiple devices
python device_simulator.py --patient-id 1 --device-id watch_1 &
python device_simulator.py --patient-id 2 --device-id watch_2 &
```

---

### METHOD 2: Real Smartwatch/Fitness Band Integration

#### **Apple Watch (iOS)**

```python
# 1. Install HealthKit framework
# 2. Use this Python library to read from companion app

# Install:
pip install pyobjc-framework-HealthKit

# Code:
import HealthKit
from datetime import datetime, timedelta

def get_heart_rate_from_healthkit():
    """Fetch heart rate from Apple Watch via HealthKit"""
    store = HealthKit.HKHealthStore()
    
    # Read heart rate samples from last 5 minutes
    heart_rate_type = HealthKit.HKQuantityType.quantityTypeForIdentifier_(
        HealthKit.HKQuantityTypeIdentifierHeartRate
    )
    
    predicate = HealthKit.HKQuery.predicateForSamplesWithStartDate_endDate_options_(
        datetime.now() - timedelta(minutes=5),
        datetime.now(),
        HealthKit.HKStatisticsOptionSeparateBySource
    )
    
    # Return latest heart rate
    return heart_rate_data
```

#### **Fitbit API (Any Device)**

```bash
# 1. Register app at https://dev.fitbit.com
# 2. Install SDK

pip install fitbit

# 3. Get OAuth credentials
```

```python
import fitbit
from fitbit.exceptions import Unauthorized
import requests

class FitbitIntegration:
    def __init__(self, client_id, client_secret, access_token):
        self.client = fitbit.Fitbit(
            client_id,
            client_secret,
            access_token=access_token
        )
    
    def get_heart_rate(self):
        """Get latest heart rate"""
        try:
            data = self.client.intraday_time_series(
                'activities/heart',
                base_date='today'
            )
            return data
        except Unauthorized:
            print("Token expired, refresh needed")
    
    def get_all_metrics(self):
        """Get all health metrics"""
        return {
            'heart_rate': self.get_heart_rate(),
            'steps': self.client.get_activities_date('today')['activities'][0].get('steps'),
            'sleep': self.client.get_sleep('today')
        }

# Usage:
# fitbit_client = FitbitIntegration(CLIENT_ID, CLIENT_SECRET, TOKEN)
# metrics = fitbit_client.get_all_metrics()
```

#### **Garmin Connect API**

```bash
pip install garminconnect
```

```python
from garminconnect import Garmin

class GarminIntegration:
    def __init__(self, email, password):
        self.client = Garmin(email, password)
        self.client.login()
    
    def get_heart_rate(self):
        """Get heart rate data"""
        data = self.client.get_heart_rates('today')
        return data
    
    def get_device_data(self):
        """Get all device data"""
        return {
            'heart': self.client.get_heart_rates('today'),
            'sleep': self.client.get_sleep_data('today'),
            'steps': self.client.get_steps_data('today')
        }
```

---

### METHOD 3: Arduino/Raspberry Pi Sensors (DIY Hardware)

#### **Parts List (under $50):**
```
1. Arduino Uno or Raspberry Pi - $25
2. Heart Rate Sensor (KY-039) - $5
3. Temperature Sensor (DHT22) - $5
4. Motion Sensor (PIR) - $3
5. WiFi Module (ESP8266) - $10
Total: ~$48
```

#### **Arduino Code**

```cpp
// Arduino IoT Data Sender

#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

// WiFi credentials
const char* ssid = "YOUR_WIFI";
const char* password = "YOUR_PASSWORD";
const char* serverUrl = "http://localhost:8000/api/iot/data/collect";

// Sensor pins
#define HEART_RATE_PIN A0
#define TEMP_SENSOR_PIN A1
#define PIR_SENSOR_PIN D1

void setup() {
    Serial.begin(115200);
    connectToWiFi();
}

void loop() {
    // Read sensors
    int heartRate = readHeartRate();
    float temperature = readTemperature();
    bool motionDetected = digitalRead(PIR_SENSOR_PIN);
    
    // Send to server
    sendData(heartRate, temperature, motionDetected);
    
    delay(30000);  // Send every 30 seconds
}

void connectToWiFi() {
    WiFi.begin(ssid, password);
    while (WiFi.status() != WL_CONNECTED) {
        delay(500);
        Serial.print(".");
    }
    Serial.println("Connected!");
}

int readHeartRate() {
    // Read analog value and convert to BPM
    int rawValue = analogRead(HEART_RATE_PIN);
    int bpm = map(rawValue, 0, 1023, 50, 200);
    return bpm;
}

float readTemperature() {
    // Read temperature sensor
    int rawValue = analogRead(TEMP_SENSOR_PIN);
    float voltage = rawValue * 5.0 / 1023.0;
    float temperature = voltage * 100.0;  // 10mV per degree C
    return temperature;
}

void sendData(int heartRate, float temperature, bool motion) {
    if (WiFi.status() == WL_CONNECTED) {
        HTTPClient http;
        
        // Create JSON payload
        StaticJsonDocument<200> doc;
        doc["patient_id"] = 1;
        doc["device_id"] = "arduino_001";
        doc["heart_rate"] = heartRate;
        doc["temperature"] = temperature;
        doc["motion_detected"] = motion;
        
        String payload;
        serializeJson(doc, payload);
        
        // Send POST request
        http.begin(serverUrl);
        http.addHeader("Content-Type", "application/json");
        int httpCode = http.POST(payload);
        
        if (httpCode > 0) {
            Serial.println("Data sent: " + String(httpCode));
        }
        
        http.end();
    }
}
```

#### **Raspberry Pi Python Code**

```python
# Raspberry Pi IoT Data Sender

import requests
import board
import adafruit_dht
import RPi.GPIO as GPIO
import time
import json

# Setup sensors
dht_device = adafruit_dht.DHT22(board.D4)  # Temperature/Humidity
GPIO.setmode(GPIO.BCM)
PIR_PIN = 17
GPIO.setup(PIR_PIN, GPIO.IN)

API_URL = "http://localhost:8000/api/iot/data/collect"
PATIENT_ID = 1
DEVICE_ID = "raspberry_pi_001"

def read_sensors():
    """Read all sensor data"""
    try:
        temperature = dht_device.temperature
        humidity = dht_device.humidity
        motion = GPIO.input(PIR_PIN)
        
        # Simulate heart rate (replace with real sensor)
        heart_rate = 75
        
        return {
            'heart_rate': heart_rate,
            'temperature': temperature,
            'spo2': 97,
            'motion_detected': motion
        }
    except RuntimeError as error:
        print(f"Sensor error: {error}")
        return None

def send_data(sensor_data):
    """Send sensor data to backend"""
    payload = {
        "patient_id": PATIENT_ID,
        "device_id": DEVICE_ID,
        **sensor_data
    }
    
    try:
        response = requests.post(API_URL, json=payload)
        print(f"✅ Data sent: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ Cannot reach server")

def main():
    """Main loop"""
    print("🚀 Raspberry Pi IoT Sensor Started")
    
    try:
        while True:
            data = read_sensors()
            if data:
                send_data(data)
            time.sleep(30)  # Send every 30 seconds
    except KeyboardInterrupt:
        print("Shutting down...")
        GPIO.cleanup()

if __name__ == "__main__":
    main()
```

---

## 🌐 FREE HOSTING PLATFORMS

### **Option 1: FREE TIER (Recommended for College)**

#### **Backend + Database**
- **Backend**: Heroku (free tier discontinued, use Railway or Render)
- **Database**: FreeSQLDatabases.com or TiDB Cloud (free)
- **Cost**: $0/month

#### **Setup Railway Backend (FREE)**

```bash
# 1. Sign up: https://railway.app
# 2. Connect GitHub or drag & drop files
# 3. Set environment variables
# 4. Deploy!

# Your app will be at: https://lisafe-backend.railway.app
```

#### **Setup TiDB Cloud Database (FREE)**

```bash
# 1. Sign up: https://tidbcloud.com
# 2. Create free cluster
# 3. Get connection string
# 4. Update .env:

DB_HOST=your-cluster.tidbcloud.com
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=healthcare_iot
```

#### **Frontend Hosting (FREE)**

- **Netlify**: Deploy React/HTML frontend for free
- **Vercel**: Next.js hosting (free)
- **GitHub Pages**: Static sites (free)

---

### **Option 2: AWS Free Tier (12 months free)**

```bash
# Create AWS account
# Get free tier eligibility

# Free for 12 months:
- RDS (MySQL): db.t2.micro
- EC2: t2.micro (750 hours/month)
- S3: 5GB storage
- Lambda: 1 million requests
```

**Setup:**
```bash
# Create RDS instance
# AWS Console → RDS → Create Database
# Select: MySQL, Free tier, Micro instance

DB_HOST=your-rds-xxxxx.rds.amazonaws.com
```

---

### **Option 3: Google Cloud Free Tier**

```bash
# $300 free credits + always-free tier

# Always free:
- Cloud SQL: 1 instance, 5GB storage
- Compute Engine: 1 e2-micro (750 hours/month)
- Cloud Storage: 5GB
```

---

## 📚 STEP-BY-STEP COLLEGE PROJECT SETUP

### **Phase 1: LOCAL DEVELOPMENT (Your Computer)**

```bash
# 1. Clone project
cd c:\Users\Deepak Gowda A\OneDrive\Lisafe

# 2. Setup backend
cd healthcare_iot_system/backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# 3. Create .env
copy .env.example .env

# 4. Edit .env
notepad .env
# Set:
# DB_HOST=localhost
# DB_USER=root
# DB_PASSWORD=root

# 5. Create MySQL database
mysql -u root -p
CREATE DATABASE healthcare_iot;
SOURCE database/schema.sql;

# 6. Start backend
python -m app.main

# 7. In another terminal, run simulator
cd ..
python device_simulator.py
```

### **Phase 2: LOCAL TESTING WITH MULTIPLE DEVICES**

```bash
# Terminal 1: Backend
cd healthcare_iot_system/backend
python -m app.main

# Terminal 2: Device 1
cd ..
python device_simulator.py --patient-id 1 --device-id watch_1 &

# Terminal 3: Device 2
python device_simulator.py --patient-id 2 --device-id watch_2 &

# Terminal 4: Device 3 (Emergency simulation)
python device_simulator.py --mode emergency --patient-id 3
```

### **Phase 3: CLOUD DEPLOYMENT (FREE)**

#### **Deploy on Railway (Easiest)**

```bash
# 1. Install Railway CLI
npm install -g @railway/cli

# 2. Login
railway login

# 3. From your project directory
cd healthcare_iot_system
railway init

# 4. Add database
railway add -d postgres

# 5. Deploy
railway up

# 6. Get URL
railway status
# Your backend is now live!
```

#### **Connect Frontend to Cloud Backend**

```javascript
// In frontend/patient/static/patient-script.js
// Change line 2:
const API_BASE = 'https://lisafe-backend.railway.app/api';
```

---

## 📱 COLLEGE PROJECT DEMO SCRIPT

### **Presentation Flow (5-10 minutes)**

```
1. Show Architecture Diagram (2 min)
   - Explain IoT → Backend → Database → Frontend

2. Start Device Simulator (1 min)
   python device_simulator.py --interval 10

3. Show Dashboard Updates (2 min)
   - Point out real-time data
   - Show heart rate updates

4. Trigger Emergency (2 min)
   - In another terminal: python device_simulator.py --mode emergency
   - Show alerts on dashboard

5. Show Database (1 min)
   - Query health_metrics table
   - Show encrypted data

6. Explain ML Model (1 min)
   - Show prediction logic
   - Discuss health risk assessment
```

**Talking Points:**
- Real-time IoT data collection
- Machine learning health analysis
- Emergency alert system
- Cloud-ready architecture

---

## 🎯 EVALUATION CHECKLIST FOR COLLEGE PROJECT

- [ ] IoT device integration working
- [ ] Real-time data display
- [ ] Emergency alerts functioning
- [ ] Database storing data correctly
- [ ] ML model generating predictions
- [ ] Three user portals working
- [ ] Authentication implemented
- [ ] Documentation complete
- [ ] Code commented
- [ ] Presentation ready

---

## 📊 EXPECTED DATABASE STRUCTURE

After running simulator, your database will have:

```sql
-- Users table
SELECT * FROM users;
-- Shows: patient, hospital, pharmacy accounts

-- Health metrics table
SELECT * FROM health_metrics;
-- Shows: heart_rate, spo2, temperature, timestamp

-- Devices table
SELECT * FROM devices;
-- Shows: device_id, patient_id, connection_status

-- Alerts table
SELECT * FROM alerts;
-- Shows: emergency alerts, timestamps, status
```

---

## 🐛 TROUBLESHOOTING

### **Issue: "Cannot connect to backend"**
```bash
# Check if backend is running
python -m app.main  # Should show "Application startup complete"
```

### **Issue: "Database connection refused"**
```bash
# Check if MySQL is running
mysql -u root -p

# Check .env file
cat .env

# Verify credentials match
```

### **Issue: "Simulator not sending data"**
```bash
# Check API URL
# Change in device_simulator.py line 16:
API_URL = "http://localhost:8000/api/iot"

# Make sure backend is running on port 8000
```

### **Issue: "Frontend not updating"**
```bash
# Check browser console (F12 → Console)
# Check if API_BASE is correct in patient-script.js
# Verify authToken exists: localStorage.getItem('authToken')
```

---

## ✨ BONUS: ADVANCED IoT FEATURES

### **1. Batch Data Send (Multiple readings at once)**

```python
def send_batch_data(patient_id, data_list):
    """Send multiple readings at once"""
    payload = {
        "patient_id": patient_id,
        "batch_data": data_list
    }
    response = requests.post(f"{API_URL}/data/batch", json=payload)
    return response.json()
```

### **2. Data Compression (For slow networks)**

```python
import gzip
import base64

def compress_data(data):
    """Compress JSON data"""
    json_str = json.dumps(data)
    compressed = gzip.compress(json_str.encode())
    return base64.b64encode(compressed).decode()
```

### **3. Offline Queue (Store locally, send later)**

```python
class OfflineQueue:
    def __init__(self, max_size=100):
        self.queue = []
        self.max_size = max_size
    
    def add(self, data):
        if len(self.queue) < self.max_size:
            self.queue.append(data)
    
    def sync(self):
        """Send all queued data"""
        for data in self.queue:
            send_data(data)
        self.queue.clear()
```

---

## 🎓 LEARNING OUTCOMES

After completing this project, you will understand:

✅ IoT device communication  
✅ Real-time data streaming  
✅ RESTful API design  
✅ Backend-frontend integration  
✅ Database design for health metrics  
✅ Machine learning predictions  
✅ Emergency alert systems  
✅ Cloud deployment  
✅ Security & authentication  
✅ Full-stack development  

---

## 📞 SUPPORT

For issues or questions:
1. Check "TROUBLESHOOTING" section above
2. Review code comments
3. Check backend logs: `python -m app.main` shows errors
4. Check frontend console: F12 → Console tab

---

**Ready to build your IoT healthcare system? Let's go! 🚀**

Last Updated: May 11, 2026
