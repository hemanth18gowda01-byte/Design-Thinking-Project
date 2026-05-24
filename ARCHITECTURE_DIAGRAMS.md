# 🏗️ IoT Healthcare System - Architecture Diagrams

## 📊 HIGH-LEVEL SYSTEM ARCHITECTURE

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                  IoT HEALTHCARE SYSTEM - COMPLETE OVERVIEW                  │
└─────────────────────────────────────────────────────────────────────────────┘

                              ┌─── PATIENTS ───┐
                              │                │
                     ┌────────▼────────┐      │
                     │  Patient Portal │      │
                     │  Dashboard      │      │
                     │  Health Metrics │      │
                     │  Emergencies    │      │
                     └────────┬────────┘      │
                              │               │
                              │     ┌─────────┴────────┐
                              │     │                  │
                     ┌────────▼────────────────────────▼────────┐
                     │                                           │
                     │          FRONTEND (HTML/CSS/JS)           │
                     │                                           │
                     │  ┌─────────────────────────────────────┐ │
                     │  │  Patient Portal (Port 5001)         │ │
                     │  │  Hospital Portal (Port 5002)        │ │
                     │  │  Pharmacy Portal (Port 5003)        │ │
                     │  └──────────────────┬──────────────────┘ │
                     │                     │                    │
                     └─────────────────────┼────────────────────┘
                                          │
                        ┌─────────────────┼─────────────────┐
                        │                 │                 │
                  HTTP/REST           HTTP/REST         HTTP/REST
                        │                 │                 │
          ┌─────────────▼─────────────────▼─────────────────▼─────────┐
          │                                                             │
          │          FASTAPI BACKEND (PORT 8000)                       │
          │                                                             │
          │  ┌──────────────────────────────────────────────────────┐ │
          │  │  Routes:                                             │ │
          │  │  • /api/auth - User authentication                  │ │
          │  │  • /api/patient - Patient endpoints                 │ │
          │  │  • /api/hospital - Hospital endpoints               │ │
          │  │  • /api/pharmacy - Pharmacy endpoints               │ │
          │  │  • /api/iot - IoT device endpoints ⭐              │ │
          │  └──────────────────────────────────────────────────────┘ │
          │                                                             │
          │  ┌──────────────────────────────────────────────────────┐ │
          │  │  Core Features:                                      │ │
          │  │  • JWT Authentication                                │ │
          │  │  • Data Encryption/Decryption                        │ │
          │  │  • ML Health Analysis                                │ │
          │  │  • Emergency Alert Generation                        │ │
          │  │  • Real-time Data Collection                         │ │
          │  └──────────────────────────────────────────────────────┘ │
          │                                                             │
          └──────────────────────────┬──────────────────────────────────┘
                                    │
                      ┌─────────────▼──────────────┐
                      │                            │
                      │  MYSQL DATABASE            │
                      │  (Local or Cloud)          │
                      │                            │
                      │  Tables:                   │
                      │  • users                   │
                      │  • patients                │
                      │  • health_metrics ⭐      │
                      │  • devices ⭐             │
                      │  • alerts ⭐              │
                      │  • hospitals              │
                      │  • doctors                │
                      │  • medicines              │
                      │  • blood_inventory        │
                      │  • appointments           │
                      │  • prescriptions          │
                      │  • emergency_records      │
                      │  • family_members         │
                      │                            │
                      └────────────────────────────┘

                    ⭐ = IoT-related components
```

---

## 🔌 IoT DATA FLOW DIAGRAM

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                         IoT DATA COLLECTION FLOW                             │
└──────────────────────────────────────────────────────────────────────────────┘

                         ┌─────────────────┐
                         │  IoT DEVICES    │
                         └────────┬────────┘
                                  │
                    ┌─────────────┼─────────────┐
                    │             │             │
            ┌───────▼────┐ ┌──────▼─────┐ ┌───▼──────────┐
            │ Smartwatch │ │   Arduino  │ │ Raspberry Pi │
            │ (Real/Sim) │ │  + Sensors │ │   + Sensors  │
            └───────┬────┘ └──────┬─────┘ └───┬──────────┘
                    │             │            │
                    │  WiFi/REST  │            │
                    │             │            │
                    └─────────────┼────────────┘
                                  │
                    ┌─────────────▼──────────────┐
                    │                            │
                    │  POST /api/iot/data/collect │
                    │                            │
                    │  Payload:                  │
                    │  {                         │
                    │    "patient_id": 1,        │
                    │    "device_id": "watch",   │
                    │    "heart_rate": 75,       │
                    │    "spo2": 97,             │
                    │    "temperature": 37.1,   │
                    │    "fall_detected": false  │
                    │  }                         │
                    │                            │
                    └─────────────┬──────────────┘
                                  │
                                  │ (1) Data Validation
                                  │
                    ┌─────────────▼──────────────┐
                    │   FastAPI Backend          │
                    │   /api/iot/data/collect   │
                    └─────────────┬──────────────┘
                                  │
                                  │ (2) Insert into health_metrics
                                  │
                    ┌─────────────▼──────────────┐
                    │   MySQL Database           │
                    │   health_metrics table    │
                    └─────────────┬──────────────┘
                                  │
                                  │ (3) Call ML Analysis
                                  │
                    ┌─────────────▼──────────────┐
                    │   ML Model Analysis        │
                    │   • Check thresholds       │
                    │   • Predict health risks   │
                    │   • Calculate risk_score   │
                    └─────────────┬──────────────┘
                                  │
                                  │ (4) Check if Alert Needed?
                                  │
                    ┌─────────────┴──────────────┐
                    │                            │
            ┌───────▼──────┐          ┌──────────▼────────┐
            │ Normal Data  │          │ Abnormal Data    │
            │ (No Alert)   │          │ (Generate Alert) │
            └───────┬──────┘          └──────────┬────────┘
                    │                            │
                    │                ┌───────────▼───────────┐
                    │                │                       │
                    │                │ Insert into alerts    │
                    │                │ table                 │
                    │                │                       │
                    │                └───────────┬───────────┘
                    │                            │
                    │        ┌───────────────────┼───────────────────┐
                    │        │                   │                   │
                    │        │ (5) Notify        │ (6) Notify        │ (7) Update
                    │        │ Dashboard         │ Hospital          │ Frontend
                    │        │                   │                   │
    ┌───────────────▼────────▼─────┐   ┌────────▼────────┐   ┌──────▼──────────┐
    │ Return to Frontend            │   │ Send Hospital   │   │ Push Alerts to  │
    │ • Store in dashboard state    │   │ Emergency       │   │ Connected       │
    │ • Update charts               │   │ Endpoint        │   │ Browsers        │
    │ • Display metrics             │   │                 │   │                 │
    └───────────────────────────────┘   └─────────────────┘   └─────────────────┘
                    │
                    │ (8) WebSocket/AJAX
                    │
    ┌───────────────▼───────────────┐
    │ Browser Updates in Real-Time   │
    │ • Heart rate gauge updates     │
    │ • Alert notifications show     │
    │ • Charts refresh               │
    └───────────────────────────────┘
```

---

## 🏥 EMERGENCY ALERT FLOW

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                         EMERGENCY DETECTION FLOW                             │
└──────────────────────────────────────────────────────────────────────────────┘

                    IoT Device Reading:
                    Heart Rate = 180 BPM ⚠️
                    SpO2 = 85% ⚠️
                                 │
                                 │
                    ┌────────────▼───────────┐
                    │  ML Model Analysis     │
                    │                        │
                    │ Check Thresholds:      │
                    │ • HR > 140? YES ✅    │
                    │ • SpO2 < 90? YES ✅   │
                    │                        │
                    │ Risk Level = CRITICAL  │
                    └────────────┬───────────┘
                                 │
                    ┌────────────▼────────────┐
                    │ Create Emergency Alert  │
                    │                         │
                    │ alert_type = "critical" │
                    │ priority = "high"       │
                    │ created_at = NOW        │
                    └────────────┬────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │ Insert into alerts DB   │
                    └────────────┬────────────┘
                                 │
                 ┌───────────────┼───────────────┐
                 │               │               │
            ┌────▼────┐  ┌───────▼────────┐  ┌──▼───────────┐
            │ Patient │  │ Family Members │  │ Hospital     │
            │ Alert   │  │ Notification   │  │ Emergency    │
            └────┬────┘  └───────┬────────┘  └──┬───────────┘
                 │               │              │
        ┌────────▼───────┐  ┌────▼──────┐  ┌───▼──────┐
        │ Browser:       │  │ SMS/Email: │  │ Dispatch │
        │ 🚨 ALERT!      │  │ "Call 911" │  │ Ambulance│
        │ Click to call  │  │            │  │          │
        │ ambulance      │  └────────────┘  └──────────┘
        └────────────────┘
                 │
            ┌────▼──────────┐
            │ Emergency     │
            │ Response Team │
            │ Dispatched    │
            │ 🚗 🚨 👨‍⚕️   │
            └───────────────┘
```

---

## 💾 DATABASE SCHEMA - IoT RELATED TABLES

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                          DATABASE SCHEMA (IoT)                               │
└──────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────┐
│      devices TABLE ⭐        │
├─────────────────────────────┤
│ id (INT, PK)                │
│ patient_id (INT, FK)        │
│ device_id (VARCHAR)         │
│ device_type (VARCHAR)       │
│ device_connected (BOOLEAN)  │
│ registered_at (TIMESTAMP)   │
│ last_sync (TIMESTAMP)       │
└─────────────────────────────┘
           │
           │ 1:N
           │
┌──────────────────────────────────────┐
│   health_metrics TABLE ⭐            │
├──────────────────────────────────────┤
│ id (INT, PK)                         │
│ patient_id (INT, FK)                 │
│ device_id (VARCHAR)                  │
│ heart_rate (INT)                     │
│ spo2 (INT)                           │
│ temperature (DECIMAL)                │
│ ecg_data (TEXT)                      │
│ fall_detected (BOOLEAN)              │
│ motion_detected (BOOLEAN)            │
│ timestamp (TIMESTAMP)                │
│ Created_at (TIMESTAMP)               │
└──────────────────────────────────────┘
           │
           │ 1:N
           │
┌──────────────────────────────────────┐
│     alerts TABLE ⭐                  │
├──────────────────────────────────────┤
│ id (INT, PK)                         │
│ patient_id (INT, FK)                 │
│ alert_type (VARCHAR)                 │
│ message (TEXT)                       │
│ severity (ENUM)                      │
│ created_at (TIMESTAMP)               │
│ resolved (BOOLEAN)                   │
│ resolved_at (TIMESTAMP)              │
└──────────────────────────────────────┘
           │
           │ 1:N
           │
┌──────────────────────────────────────┐
│  emergency_records TABLE ⭐          │
├──────────────────────────────────────┤
│ id (INT, PK)                         │
│ patient_id (INT, FK)                 │
│ alert_id (INT, FK)                   │
│ hospital_id (INT, FK)                │
│ dispatched_at (TIMESTAMP)            │
│ arrival_time (TIMESTAMP)             │
│ status (ENUM)                        │
│ notes (TEXT)                         │
└──────────────────────────────────────┘
```

---

## 🔄 THREE IoT INTEGRATION METHODS

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                   IoT DEVICE INTEGRATION OPTIONS                             │
└──────────────────────────────────────────────────────────────────────────────┘

METHOD 1: DEVICE SIMULATOR (Perfect for College) ⭐
═══════════════════════════════════════════════════════

┌─────────────────────┐
│ device_simulator.py │  ← You have this!
│                     │
│ Features:           │
│ • No hardware       │
│ • Realistic data    │
│ • Emergency sim     │
│ • Stress test       │
│ • 100% FREE         │
└────────┬────────────┘
         │
         │ POST /api/iot/data/collect
         │
         ▼
    FastAPI Backend → MySQL → Frontend Dashboard


METHOD 2: REAL SMARTWATCH (Production-like)
═════════════════════════════════════════════

     Apple Watch              Fitbit              Garmin Watch
          │                    │                      │
          │                    │                      │
    HealthKit API         Fitbit API            Garmin API
    (Complex)             (Recommended)         (Good)
          │                    │                      │
          └────────┬───────────┴──────────┬───────────┘
                   │
         Python SDK / OAuth Tokens
                   │
                   ▼
         Your Backend Code (Copy from templates)
                   │
         POST /api/iot/data/collect
                   │
                   ▼
         FastAPI Backend → MySQL → Frontend Dashboard


METHOD 3: DIY SENSORS (Arduino/Raspberry Pi)
═════════════════════════════════════════════

    Heart Rate Sensor      DHT22 Temperature      PIR Motion Sensor
            │                   │                       │
            └─────────┬─────────┴──────────┬────────────┘
                      │
            Arduino/Raspberry Pi
            (Running Code)
                      │
              WiFi + HTTP/REST
                      │
         POST /api/iot/data/collect
                      │
                      ▼
         FastAPI Backend → MySQL → Frontend Dashboard

Cost: ~$50 for complete setup ✅
```

---

## 🌐 CLOUD DEPLOYMENT ARCHITECTURE

```
┌──────────────────────────────────────────────────────────────────────────────┐
│               FREE CLOUD DEPLOYMENT (100% FREE!)                            │
└──────────────────────────────────────────────────────────────────────────────┘

LOCAL MACHINE                    INTERNET                    CLOUD SERVERS
═════════════════                ════════                    ═════════════

Patient 1 ┐
Patient 2 ├─────┐               Requests     Railway.app
Patient 3 │     │               (HTTPS)      ┌──────────────┐
Doctor    │     │         ◄────────────►     │ FastAPI      │
Hospital  │     │                            │ Backend      │
          │     │                            │ (Free Tier)  │
Pharmacy  │     │                            └──────┬───────┘
          │     │                                   │
          │     └──────────────┬────────────────────┤
          │         http://    │  Connection        │
          │         localhost  │  String            │
          │                    │                    │
          ▼                    │  TiDB.Cloud        │
Browser + Dashboard            │  ┌──────────────┐  │
(localhost:5001)               │  │ MySQL        │  │
                               │  │ Database     │  │
                               │  │ (Free Tier)  │  │
                               │  │ 5GB Storage  │  │
                               │  └──────────────┘  │
                               │                    │
                               └────────────────────┘

Frontend Deployment (Vercel):
┌────────────────────────────┐
│ Patient Portal             │
│ Hospital Portal            │
│ Pharmacy Portal            │
│ (Static Files - Free)      │
└────────────────────────────┘

Total Cost: $0/month (Forever free for college!)
```

---

## 📱 FRONTEND COMPONENT ARCHITECTURE

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                    FRONTEND COMPONENT STRUCTURE                             │
└──────────────────────────────────────────────────────────────────────────────┘

                    ┌─────────────────────────┐
                    │  Patient Dashboard      │
                    │  (index.html)           │
                    └────────────┬────────────┘
                                 │
            ┌────────────────────┼────────────────────┐
            │                    │                    │
     ┌──────▼──────┐     ┌───────▼────────┐   ┌──────▼──────┐
     │ HTML:       │     │ CSS Styles:    │   │ JavaScript: │
     │ • Forms     │     │ • Responsive   │   │ • AJAX      │
     │ • Sections  │     │ • Colors       │   │ • Real-time │
     │ • Charts    │     │ • Layout       │   │ • Events    │
     └──────┬──────┘     └────────────────┘   └──────┬──────┘
            │                                        │
            └────────────────┬───────────────────────┘
                             │
                ┌────────────▼────────────┐
                │ patient-script.js       │
                │                         │
                │ • Authentication        │
                │ • Data loading          │
                │ • API calls             │
                │ • Event handlers        │
                │ • Chart updates         │
                └────────────┬────────────┘
                             │
                ┌────────────▼────────────┐
                │ iot-realtime.js ⭐     │
                │                         │
                │ • Auto-refresh data     │
                │ • Real-time updates     │
                │ • Alert handling        │
                │ • Emergency dispatch    │
                │ • Browser notifications │
                └────────────┬────────────┘
                             │
                             │ AJAX/Fetch
                             │
                    FastAPI Backend Server
```

---

## ✅ DEPLOYMENT CHECKLIST DIAGRAM

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                     DEPLOYMENT PROGRESS TRACKER                             │
└──────────────────────────────────────────────────────────────────────────────┘

PHASE 1: LOCAL SETUP (Week 1)
═════════════════════════════
[✓] Install Python 3.8+
[✓] Install MySQL 5.7+
[✓] Create virtual environment
[✓] Install dependencies (pip install -r requirements.txt)
[✓] Setup .env file
[✓] Create database
[✓] Run backend (python -m app.main)
[✓] Run simulator (python device_simulator.py)
[✓] View dashboard (http://localhost:5001)


PHASE 2: INTEGRATION (Week 2-3)
═════════════════════════════════
[ ] Choose: Simulator OR Real Device OR Arduino
[ ] If Real Device: Get API credentials
[ ] If Arduino: Buy parts and build
[ ] Update configuration files
[ ] Test data flow
[ ] Verify database inserts
[ ] Check emergency alerts
[ ] Test on multiple devices


PHASE 3: CLOUD DEPLOYMENT (Week 4)
════════════════════════════════════
[ ] Create GitHub account
[ ] Push code to GitHub
[ ] Create Railway account
[ ] Deploy backend to Railway
[ ] Create TiDB Cloud account
[ ] Create database on TiDB
[ ] Import schema to cloud DB
[ ] Update Railway environment variables
[ ] Test cloud backend
[ ] Create Vercel account
[ ] Deploy frontend to Vercel
[ ] Update API URLs in frontend
[ ] Test all 3 portals
[ ] Verify device simulator works with cloud


PHASE 4: FINALIZATION (Week 5)
═══════════════════════════════
[ ] Test all features end-to-end
[ ] Test on mobile devices
[ ] Test emergency scenarios
[ ] Document deployment steps
[ ] Create presentation slides
[ ] Record demo video
[ ] Final code review
[ ] Submit project (Collect URLs + code!)

═══════════════════════════════════════════════════════════
Total Time: 4-5 weeks
Total Cost: $0
Difficulty: Intermediate
Grade Potential: A+ 🎓
═══════════════════════════════════════════════════════════
```

---

## 🎯 KEY FILES LOCATION MAP

```
healthcare_iot_system/
│
├── device_simulator.py ⭐⭐⭐
│   └─ Run this for demo!
│
├── backend/
│   ├── app/routes/iot.py ⭐⭐
│   │   └─ IoT endpoints
│   │
│   ├── app/utils/ml_model.py ⭐
│   │   └─ Health analysis
│   │
│   └── app/main.py
│       └─ Backend start
│
├── frontend/
│   └── patient/static/
│       ├── iot-realtime.js ⭐⭐
│       │   └─ Real-time updates
│       │
│       └── patient-script.js ⭐
│           └─ Dashboard logic
│
├── database/
│   └── schema.sql ⭐
│       └─ DB structure
│
└── IOT_*.md
    └─ Documentation
```

---

**This is your complete architecture! Everything is connected and ready to go! 🚀**
