# Getting Started Guide - Healthcare IoT System

## 🚀 5-Minute Setup

### Prerequisites
- Python 3.8+
- MySQL Server
- Git

### Installation

1. **Clone and navigate**
   ```bash
   cd healthcare_iot_system
   ```

2. **Run quick start**
   ```bash
   # Linux/Mac
   bash quick-start.sh
   
   # Windows
   quick-start.bat
   ```

3. **Start services** (in separate terminals)
   ```bash
   # Terminal 1: Backend
   cd backend
   source venv/bin/activate  # Windows: venv\Scripts\activate
   python app/main.py
   
   # Terminal 2: Patient
   cd frontend/patient
   python -m http.server 3000
   
   # Terminal 3: Hospital
   cd frontend/hospital
   python -m http.server 3001
   
   # Terminal 4: Pharmacy
   cd frontend/pharmacy
   python -m http.server 3002
   ```

4. **Access the application**
   - Patient: http://localhost:3000/templates/index.html
   - Hospital: http://localhost:3001/templates/index.html
   - Pharmacy: http://localhost:3002/templates/index.html
   - API Docs: http://localhost:8000/docs

---

## 📝 First Steps

### 1. Create Accounts

**Patient Account:**
1. Visit Patient Dashboard
2. Click "Signup" or use the registration API
3. Fill in basic information
4. Complete profile setup

**Hospital Account:**
1. Use hospital registration API or interface
2. Add bed information
3. Register doctors
4. Set up pricing

**Pharmacy Account:**
1. Use pharmacy registration API
2. Add medicine inventory
3. Setup blood bank
4. Configure delivery options

### 2. Connect IoT Device

```bash
# Register a smartwatch device
curl -X POST http://localhost:8000/api/iot/device/register \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": 1,
    "device_id": "smartwatch_001",
    "device_type": "smartwatch"
  }'
```

### 3. Start Health Monitoring

```bash
# Record health metrics
curl -X POST http://localhost:8000/api/patient/health-metrics \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": 1,
    "heart_rate": 72,
    "spo2": 98,
    "temperature": 36.8,
    "motion_detected": true,
    "fall_detected": false
  }'
```

### 4. View Dashboard

Login to patient dashboard and see:
- Real-time metrics
- Health trends
- Predictions
- Alerts

---

## 🧪 Testing IoT Device Data

### Simulate Device Readings

Create `test_iot.py`:

```python
import requests
import time
import random

API_URL = "http://localhost:8000/api"
PATIENT_ID = 1

def send_metric():
    data = {
        "patient_id": PATIENT_ID,
        "heart_rate": random.randint(60, 100),
        "spo2": random.randint(95, 100),
        "temperature": round(random.uniform(36.5, 37.5), 1),
        "motion_detected": True,
        "fall_detected": False
    }
    
    response = requests.post(
        f"{API_URL}/iot/data/collect",
        json=data,
        headers={"Authorization": f"Bearer {TOKEN}"}
    )
    
    print(f"Sent: {data}")
    print(f"Response: {response.json()}")

# Send metrics every 30 seconds
while True:
    send_metric()
    time.sleep(30)
```

Run:
```bash
python test_iot.py
```

### Test Emergency Scenario

```bash
# Send critical readings
curl -X POST http://localhost:8000/api/patient/health-metrics \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": 1,
    "heart_rate": 150,
    "spo2": 85,
    "temperature": 39.5,
    "fall_detected": true
  }'

# Check alerts
curl -X GET http://localhost:8000/api/patient/alerts/1
```

---

## 👥 User Roles & Workflows

### Patient Workflow
1. Register account
2. Connect wearable device
3. Monitor real-time health
4. Submit daily questionnaire (8 PM)
5. View health predictions
6. Add family members
7. Book hospital appointments
8. Request prescriptions
9. Order medicines
10. Emergency blood request

### Hospital Workflow
1. Register hospital
2. Update bed availability
3. Add doctors with specializations
4. Manage appointments
5. Handle emergency dispatch
6. Update patient records
7. Generate reports
8. Monitor patient vital signs

### Pharmacy Workflow
1. Register pharmacy
2. Add medicine inventory
3. Manage blood bank
4. Process medicine orders
5. Fulfill blood requests
6. Track deliveries

---

## 🎯 Key API Endpoints

### Authentication
```bash
# Register
POST /api/auth/register

# Login
POST /api/auth/login

# Get current user
GET /api/auth/me
```

### Patient Health
```bash
# Record metrics
POST /api/patient/health-metrics

# Get metrics
GET /api/patient/health-metrics/{id}

# Submit daily report
POST /api/patient/daily-questionnaire

# Get predictions
GET /api/patient/predictions/{id}

# Get health score
GET /api/patient/health-score/{id}

# Get alerts
GET /api/patient/alerts/{id}
```

### Hospital
```bash
# Get all hospitals
GET /api/hospital/all

# Get hospital details
GET /api/hospital/details/{id}

# Get doctors
GET /api/hospital/doctors/{id}

# Book appointment
POST /api/hospital/appointments

# Dispatch ambulance
POST /api/hospital/emergency/dispatch
```

### Pharmacy
```bash
# Get all pharmacies
GET /api/pharmacy/all

# Search medicines
GET /api/pharmacy/medicines/search/{name}

# Search blood
GET /api/pharmacy/blood/search/{blood_type}

# Request blood
POST /api/pharmacy/blood-request
```

### IoT
```bash
# Register device
POST /api/iot/device/register

# Collect data
POST /api/iot/data/collect

# Get latest data
GET /api/iot/data/latest/{id}

# Device status
GET /api/iot/device/status/{id}
```

---

## 📊 Dashboard Walkthrough

### Patient Dashboard
- **Dashboard Tab**: Health score, real-time metrics, alerts
- **Health Data**: Device connection, metric history
- **Predictions**: Disease risk assessment
- **Prescriptions**: Active and completed medicines
- **Hospitals**: Find and book appointments
- **Pharmacy**: Search and order medicines
- **Blood Bank**: Emergency blood requests
- **Family**: Add emergency contacts
- **Profile**: Update personal information

### Hospital Dashboard
- **Dashboard**: Bed status, statistics, emergencies
- **Hospital Info**: Update hospital details
- **Beds**: Manage bed inventory
- **Doctors**: Add and manage medical staff
- **Appointments**: View and manage bookings
- **Patient Records**: Access patient data
- **Emergency**: Handle emergency cases
- **Reports**: Generate analytics

### Pharmacy Dashboard
- **Dashboard**: Inventory status
- **Medicines**: Add and manage stock
- **Blood Bank**: Manage blood inventory
- **Orders**: Process medicine orders
- **Blood Requests**: Fulfill emergency requests

---

## 🔧 Customization

### Change Ports
Edit terminal commands:
```bash
python -m http.server 3000  # Change 3000 to desired port
```

### Change API URL
In JavaScript files, update:
```javascript
const API_BASE_URL = 'http://your-server:8000/api';
```

### Add Custom Predictions
Edit `backend/app/utils/ml_model.py` to add more disease predictions.

### Customize Theme
Edit CSS files:
- `frontend/patient/static/patient-style.css`
- `frontend/hospital/static/hospital-style.css`

---

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Find process
lsof -i :8000

# Kill process
kill -9 <PID>
```

### Database Connection Error
1. Check MySQL is running
2. Verify credentials in `.env`
3. Confirm database exists

### Module Not Found
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### CORS Issues
Check `.env` settings and update CORS origins if needed.

---

## 📱 Mobile-Friendly Access

The dashboards are responsive and work on mobile devices. Access:
- **Patient**: http://your-ip:3000/templates/index.html
- **Hospital**: http://your-ip:3001/templates/index.html
- **Pharmacy**: http://your-ip:3002/templates/index.html

---

## 🔐 Important Security Notes

1. **Change default credentials** in `.env`
2. **Use HTTPS** in production
3. **Generate strong SECRET_KEY** for JWT
4. **Enable CORS** for your domain only
5. **Use environment variables** for all secrets
6. **Implement rate limiting** (recommended)
7. **Regular backups** of MySQL database

---

## 📚 Next Steps

1. Review [Deployment Guide](DEPLOYMENT_GUIDE.md) for production setup
2. Check [API Documentation](http://localhost:8000/docs) for all endpoints
3. Explore database schema in `database/schema.sql`
4. Implement real IoT device integration
5. Train custom ML models for better predictions

---

## ❓ FAQ

**Q: How do I add more hospitals?**
A: Use the hospital registration endpoint or admin interface.

**Q: Can I integrate real smartwatches?**
A: Yes, use the IoT data collection endpoint.

**Q: How is patient data encrypted?**
A: Using AES-256 encryption and bcrypt password hashing.

**Q: What happens during an emergency?**
A: System auto-alerts family and dispatches ambulance.

**Q: Can I customize predictions?**
A: Yes, modify ML models in `ml_model.py`.

---

## 📞 Support

For issues or questions:
- Review [Deployment Guide](DEPLOYMENT_GUIDE.md)
- Check API docs at http://localhost:8000/docs
- Review error logs in terminal

---

**Ready to save lives? Let's go! 💚**
