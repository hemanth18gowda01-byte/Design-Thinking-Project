# 🚀 IoT INTEGRATION - QUICK REFERENCE CARD

## ⚡ 5-MINUTE QUICK START

```bash
# Terminal 1: Backend
cd healthcare_iot_system/backend
python -m app.main

# Terminal 2: Device Simulator
cd healthcare_iot_system
python device_simulator.py
```

**Then open**: http://localhost:5001 → See live data! ✅

---

## 📱 SIMULATOR COMMANDS

```bash
# Normal mode (every 30 seconds)
python device_simulator.py

# Fast mode (every 10 seconds) - Good for demo
python device_simulator.py --interval 10

# Emergency mode - Test alerts
python device_simulator.py --mode emergency

# Custom patient
python device_simulator.py --patient-id 5

# Multiple devices (run in separate terminals)
python device_simulator.py --device-id watch_1 --patient-id 1 &
python device_simulator.py --device-id watch_2 --patient-id 2 &
```

---

## 🏥 REAL DEVICE INTEGRATION

### Apple Watch
```
iPhone Health App → HealthKit API → Your Backend
Library: pyobjc-framework-HealthKit
```

### Fitbit
```
Fitbit Device → Fitbit API → Your Backend
Library: pip install fitbit
https://dev.fitbit.com → Get OAuth Token
```

### Garmin
```
Garmin Watch → Garmin Connect API → Your Backend
Library: pip install garminconnect
https://connect.garmin.com → Login Credentials
```

### Arduino/Raspberry Pi
```
Sensors → Arduino/RPi → WiFi → Your Backend
Languages: C++ (Arduino) or Python (Raspberry Pi)
Cost: ~$50 for complete sensor kit
```

---

## 🌐 FREE CLOUD HOSTING

| Platform | Backend | Database | Cost | Setup Time |
|----------|---------|----------|------|-----------|
| **Railway** | ✅ Free | ✅ Free | $0 | 5 min |
| **Heroku** | ❌ Discontinued | - | - | - |
| **Render** | ✅ Free | ✅ Free | $0 | 5 min |
| **AWS** | ✅ Free (12mo) | ✅ Free (12mo) | $0 (12mo) | 10 min |
| **GCP** | ✅ Free | ✅ Free | $0 (12mo) | 10 min |

**Recommended for College**: Railway + TiDB Cloud

---

## 📊 API ENDPOINTS

### Register Device
```bash
POST /api/iot/device/register
Body: {
  "patient_id": 1,
  "device_id": "smartwatch_001",
  "device_type": "smartwatch"
}
```

### Send Data
```bash
POST /api/iot/data/collect
Body: {
  "patient_id": 1,
  "device_id": "smartwatch_001",
  "heart_rate": 75,
  "spo2": 97,
  "temperature": 37.1,
  "fall_detected": false
}
```

### Get Latest Data
```bash
GET /api/iot/latest-data
Headers: Authorization: Bearer {token}
```

### Unregister Device
```bash
POST /api/iot/device/unregister
Body: { "patient_id": 1 }
```

---

## 💾 DATABASE SCHEMA

```sql
-- Devices Table
CREATE TABLE devices (
  id INT PRIMARY KEY AUTO_INCREMENT,
  patient_id INT,
  device_id VARCHAR(100),
  device_type VARCHAR(50),
  connected BOOLEAN,
  created_at TIMESTAMP
);

-- Health Metrics Table
CREATE TABLE health_metrics (
  id INT PRIMARY KEY AUTO_INCREMENT,
  patient_id INT,
  heart_rate INT,
  spo2 INT,
  temperature DECIMAL(5,2),
  ecg_data TEXT,
  fall_detected BOOLEAN,
  timestamp TIMESTAMP
);

-- Alerts Table
CREATE TABLE alerts (
  id INT PRIMARY KEY AUTO_INCREMENT,
  patient_id INT,
  alert_type VARCHAR(50),
  message TEXT,
  created_at TIMESTAMP,
  resolved BOOLEAN
);
```

---

## 🔧 .ENV CONFIGURATION

```env
# Local Development
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=root
DB_NAME=healthcare_iot

# Cloud Deployment (Railway)
DB_HOST=your-railway-db.railway.app
DB_USER=postgres
DB_PASSWORD=your_password
DB_NAME=lisafe

# Security
SECRET_KEY=your-256-bit-key-here
ENCRYPTION_KEY=your-32-char-key-here
DEBUG=False
```

---

## 🎯 HEALTH METRIC THRESHOLDS

| Metric | Normal | Alert | Emergency |
|--------|--------|-------|-----------|
| Heart Rate | 60-100 | <50, >140 | <40, >180 |
| SpO2 | 95-100% | 90-94% | <90% |
| Temperature | 36.5-37.5°C | >38.5°C, <35°C | >39°C, <34°C |
| Fall Detected | No | - | Yes ✅ Alert |

---

## 📂 FILE LOCATIONS

```
healthcare_iot_system/
├── device_simulator.py              ← Run this for demo
├── IOT_INTEGRATION_GUIDE.md          ← Full guide
├── backend/
│   ├── app/routes/iot.py            ← API endpoints
│   ├── app/utils/ml_model.py        ← Health analysis
│   └── requirements.txt              ← Dependencies
└── frontend/
    └── patient/
        └── static/
            ├── iot-realtime.js      ← Real-time updates
            └── patient-script.js    ← Dashboard
```

---

## 🧪 TESTING CHECKLIST

- [ ] Backend running on http://localhost:8000
- [ ] Frontend running on http://localhost:5001
- [ ] Database connected (MySQL running)
- [ ] Device simulator running
- [ ] Data appearing on dashboard
- [ ] Alerts showing correctly
- [ ] Database has data: `SELECT * FROM health_metrics`
- [ ] Emergency simulation working
- [ ] All 3 user portals accessible

---

## 🚨 EMERGENCY ALERT FLOW

```
Device sends critical data
    ↓
Backend analyzes (ML Model)
    ↓
Threshold exceeded?
    ↓
Yes → Create alert in DB
    ↓
Notify patient (Browser alert)
    ↓
Notify family members
    ↓
Notify hospital
    ↓
Alert visible on dashboard
```

---

## 📱 FRONTEND REAL-TIME DISPLAY

Add this to HTML:
```html
<script src="static/iot-realtime.js"></script>
```

Then JavaScript handles:
- ✅ Fetch data every 5 seconds
- ✅ Update metrics display
- ✅ Show health status (green/yellow/red)
- ✅ Display alerts
- ✅ Browser notifications
- ✅ Update charts

---

## 🎓 COLLEGE PROJECT STRUCTURE

### Week 1: Foundation
- [ ] Setup local environment
- [ ] Run device simulator
- [ ] Understand data flow

### Week 2: Integration
- [ ] Add real IoT device (or simulator)
- [ ] Test all endpoints
- [ ] Verify database

### Week 3: Features
- [ ] Emergency alerts
- [ ] ML predictions
- [ ] Analytics dashboard

### Week 4: Deployment
- [ ] Deploy to Railway/AWS
- [ ] Setup database backup
- [ ] Create presentation

---

## 📊 DEMO TALKING POINTS

1. **Real-time Data**: Show device sending data continuously
2. **AI Analysis**: Explain ML model detecting anomalies
3. **Emergency Response**: Trigger alert, show notification
4. **Multiple Users**: Run simulator for different patients
5. **Cloud Ready**: Mention deployment to Railway/AWS
6. **Security**: Highlight encryption and authentication

---

## 🐛 COMMON ISSUES & FIXES

| Issue | Fix |
|-------|-----|
| Backend won't start | Check port 8000 not in use |
| Simulator won't connect | Verify backend is running |
| No data showing | Check auth token in browser storage |
| Database error | Verify MySQL running: `mysql -u root -p` |
| Chart not updating | Refresh page (F5) |

---

## 📚 DOCUMENTATION FILES

1. **README.md** - Project overview
2. **DEPLOYMENT_GUIDE.md** - Setup & deployment
3. **PROJECT_SUMMARY.md** - Features checklist
4. **IOT_INTEGRATION_GUIDE.md** - Full IoT guide (this)
5. **COMPLETION_REPORT.md** - What was built

---

## 🔗 USEFUL LINKS

- FastAPI Docs: http://localhost:8000/docs
- Fitbit API: https://dev.fitbit.com
- Arduino IDE: https://www.arduino.cc/en/software
- Railway: https://railway.app
- TiDB Cloud: https://tidbcloud.com

---

## ✨ PRO TIPS

```
💡 Tip 1: Use --interval 5 for faster testing
💡 Tip 2: Run multiple simulators for stress testing
💡 Tip 3: Check browser console (F12) for errors
💡 Tip 4: Export data for analysis: exportIoTData()
💡 Tip 5: Set DEBUG=True for detailed logs
```

---

## 🎯 SUCCESS CRITERIA

Your IoT integration is working when:

✅ Device simulator connects  
✅ Data appears in dashboard  
✅ Database stores readings  
✅ Alerts trigger on abnormal values  
✅ Frontend updates every 5 seconds  
✅ No errors in console  
✅ All 3 portals display data  

---

## 🏆 BONUS FEATURES

```python
# Add these to .py files for advanced features:

# 1. Data compression
import gzip
compressed = gzip.compress(data)

# 2. Batch uploads
for data in batch:
    send_data(data)

# 3. Offline queue
queue.add(data)
queue.sync_when_online()

# 4. Real-time analysis
predictions = ml_model.predict(metrics)

# 5. Emergency dispatch
notify_ambulance(patient_location)
```

---

**You're ready to demonstrate a professional IoT healthcare system! 🚀**

**Support**: Refer to IOT_INTEGRATION_GUIDE.md for detailed explanations
