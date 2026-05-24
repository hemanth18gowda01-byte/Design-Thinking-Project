# Healthcare IoT System - Deployment Guide

## Overview
Complete healthcare IoT system with real-time health monitoring, ML predictions, and emergency management.

## Project Structure

```
healthcare_iot_system/
├── backend/
│   ├── app/
│   │   ├── models/          # Pydantic schemas
│   │   ├── routes/          # API endpoints
│   │   ├── utils/           # Utilities (ML, security, encryption)
│   │   ├── config.py        # Configuration
│   │   ├── database.py      # Database connection
│   │   └── main.py          # FastAPI app
│   ├── requirements.txt
│   ├── .env.example
│   └── Dockerfile
├── frontend/
│   ├── patient/             # Patient interface
│   ├── hospital/            # Hospital interface
│   └── pharmacy/            # Pharmacy interface
├── database/
│   └── schema.sql           # MySQL schema
└── README.md
```

## Installation & Setup

### Prerequisites
- Python 3.8+
- MySQL Server
- Node.js (optional, for frontend tooling)
- Docker & Docker Compose (optional)

### Step 1: Database Setup

1. **Create MySQL Database**
   ```bash
   mysql -u root -p < database/schema.sql
   ```

2. **Or manually:**
   ```bash
   mysql -u root -p
   CREATE DATABASE healthcare_iot;
   USE healthcare_iot;
   source database/schema.sql;
   ```

### Step 2: Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate
   
   # Linux/Mac
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   # Copy example env file
   cp .env.example .env
   
   # Edit .env with your settings
   ```

   **Important .env variables:**
   ```
   DB_HOST=localhost
   DB_USER=root
   DB_PASSWORD=your_password
   DB_NAME=healthcare_iot
   SECRET_KEY=your-secret-key-change-in-production
   ENCRYPTION_KEY=your-encryption-key-32-chars-long!!
   ```

5. **Run backend**
   ```bash
   # Using uvicorn directly
   python app/main.py
   
   # Or using uvicorn command
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

   Backend will be available at: `http://localhost:8000`

### Step 3: Frontend Setup

#### Patient Interface
```bash
cd frontend/patient

# For simple HTTP server
python -m http.server 3000

# Or use Flask development server (create app.py first)
# python app.py
```

Access at: `http://localhost:3000/templates/index.html`

#### Hospital Interface
```bash
cd frontend/hospital

# For simple HTTP server
python -m http.server 3001
```

Access at: `http://localhost:3001/templates/index.html`

#### Pharmacy Interface
```bash
cd frontend/pharmacy

# For simple HTTP server
python -m http.server 3002
```

Access at: `http://localhost:3002/templates/index.html`

---

## Using Docker (Recommended)

### Step 1: Build Docker Images

```bash
# Build backend image
cd backend
docker build -t healthcare-iot-backend .

# Build frontend images (if Dockerfile provided)
cd ../frontend/patient
docker build -t healthcare-iot-patient .
```

### Step 2: Run with Docker Compose

Create `docker-compose.yml` in project root:

```yaml
version: '3.8'

services:
  mysql:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: root_password
      MYSQL_DATABASE: healthcare_iot
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql
      - ./database/schema.sql:/docker-entrypoint-initdb.d/schema.sql

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      DB_HOST: mysql
      DB_USER: root
      DB_PASSWORD: root_password
      DB_NAME: healthcare_iot
      SECRET_KEY: ${SECRET_KEY}
    depends_on:
      - mysql
    volumes:
      - ./backend:/app

  patient-frontend:
    image: nginx:latest
    ports:
      - "3000:80"
    volumes:
      - ./frontend/patient:/usr/share/nginx/html

  hospital-frontend:
    image: nginx:latest
    ports:
      - "3001:80"
    volumes:
      - ./frontend/hospital:/usr/share/nginx/html

  pharmacy-frontend:
    image: nginx:latest
    ports:
      - "3002:80"
    volumes:
      - ./frontend/pharmacy:/usr/share/nginx/html

volumes:
  mysql_data:
```

Run with:
```bash
docker-compose up -d
```

---

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register user
- `POST /api/auth/login` - Login user
- `POST /api/auth/logout` - Logout
- `GET /api/auth/me` - Get current user

### Patient
- `POST /api/patient/register` - Register patient
- `GET /api/patient/profile/{id}` - Get patient profile
- `POST /api/patient/health-metrics` - Record health metric
- `GET /api/patient/health-metrics/{id}` - Get health metrics
- `POST /api/patient/daily-questionnaire` - Submit daily report
- `GET /api/patient/predictions/{id}` - Get disease predictions
- `GET /api/patient/alerts/{id}` - Get alerts

### Hospital
- `POST /api/hospital/register` - Register hospital
- `GET /api/hospital/all` - Get all hospitals
- `POST /api/hospital/beds` - Add/update beds
- `POST /api/hospital/doctors` - Add doctor
- `POST /api/hospital/appointments` - Book appointment
- `POST /api/hospital/emergency/dispatch` - Dispatch ambulance

### Pharmacy
- `POST /api/pharmacy/register` - Register pharmacy
- `GET /api/pharmacy/all` - Get all pharmacies
- `POST /api/pharmacy/medicines` - Add medicine
- `GET /api/pharmacy/medicines/{id}` - Get medicines
- `POST /api/pharmacy/blood-request` - Request blood

### IoT
- `POST /api/iot/device/register` - Register device
- `POST /api/iot/data/collect` - Collect device data
- `GET /api/iot/data/latest/{id}` - Get latest data
- `GET /api/iot/device/status/{id}` - Get device status

---

## Testing the System

### 1. Register Users

**Patient:**
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "patient1",
    "email": "patient1@example.com",
    "password": "password123",
    "user_type": "patient"
  }'
```

**Hospital:**
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "hospital1",
    "email": "hospital1@example.com",
    "password": "password123",
    "user_type": "hospital"
  }'
```

**Pharmacy:**
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "pharmacy1",
    "email": "pharmacy1@example.com",
    "password": "password123",
    "user_type": "pharmacy"
  }'
```

### 2. Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "patient1",
    "password": "password123"
  }'
```

### 3. Record Health Metrics
```bash
curl -X POST http://localhost:8000/api/patient/health-metrics \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "patient_id": 1,
    "heart_rate": 75,
    "spo2": 98,
    "temperature": 36.8,
    "fall_detected": false
  }'
```

### 4. Get Predictions
```bash
curl -X GET http://localhost:8000/api/patient/predictions/1 \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## Data Seeding (Sample Data)

Create `seed.sql` to add default hospital, pharmacy, and blood bank:

```sql
-- Insert default hospital
INSERT INTO hospitals (user_id, hospital_name, address, phone, email, city, state, ambulance_available)
VALUES (2, 'City Medical Center', '123 Hospital St', '555-0100', 'admin@citymedical.com', 'New York', 'NY', TRUE);

-- Insert default pharmacy
INSERT INTO pharmacies (user_id, pharmacy_name, address, phone, email, city, state, delivery_available)
VALUES (3, 'Care Pharmacy', '456 Pharmacy Ave', '555-0200', 'admin@carepharmacy.com', 'New York', 'NY', TRUE);

-- Insert blood bank data
INSERT INTO blood_bank (pharmacy_id, blood_type, units_available, donor_name)
VALUES 
(1, 'O+', 50, 'Blood Donors'),
(1, 'A+', 30, 'Blood Donors'),
(1, 'B+', 25, 'Blood Donors'),
(1, 'AB+', 15, 'Blood Donors');
```

---

## Key Features & Usage

### 1. Patient Dashboard
- Real-time health monitoring
- Health score tracking
- Disease prediction alerts
- Prescription management
- Hospital booking
- Blood bank requests
- Family emergency contacts

### 2. Hospital Dashboard
- Bed management
- Doctor scheduling
- Patient appointments
- Emergency response
- Ambulance dispatch
- Patient records

### 3. Pharmacy Dashboard
- Medicine inventory
- Blood bank management
- Medicine orders
- Emergency blood requests

### 4. IoT Device Integration
- Register smartwatch/devices
- Real-time data collection
- Automatic alert generation
- Historical data tracking

---

## Security Notes

1. **Change default credentials** in .env
2. **Use HTTPS** in production
3. **Enable CORS** properly (currently allows all origins)
4. **Hash passwords** using bcrypt ✓
5. **Encrypt sensitive data** in database
6. **Use environment variables** for secrets ✓
7. **Implement rate limiting** (recommended)
8. **Add input validation** (recommended)

---

## Troubleshooting

### Database Connection Error
```
Check if MySQL is running
Verify credentials in .env
Confirm database exists: SHOW DATABASES;
```

### Port Already in Use
```bash
# Find process using port
lsof -i :8000

# Kill process
kill -9 <PID>
```

### CORS Issues
Update `allowed_origins` in `backend/app/main.py`

### Module Not Found
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Performance Optimization

1. Add database indexes ✓ (already in schema)
2. Implement caching (Redis recommended)
3. Use connection pooling
4. Optimize ML model inference
5. Implement pagination for large datasets

---

## Next Steps & Enhancements

1. **Real IoT Device Integration**
   - Connect actual smartwatches
   - Implement MQTT protocol
   - Add device firmware

2. **Advanced ML Models**
   - Train custom models
   - Integrate TensorFlow/PyTorch
   - Add more disease predictions

3. **Mobile App**
   - React Native/Flutter
   - Push notifications
   - Offline data sync

4. **Real-time Communication**
   - WebSockets for live alerts
   - Video consultations
   - Chat system

5. **Analytics & Reporting**
   - Advanced analytics
   - Export reports (PDF)
   - Dashboard customization

6. **Payment Integration**
   - Stripe/PayPal
   - Hospital billing
   - Prescription payment

7. **Compliance**
   - HIPAA compliance
   - GDPR compliance
   - Data backup & recovery

---

## Support & Contact

For issues or questions:
1. Check API documentation
2. Review error logs
3. Contact development team

---

## License

This project is for educational and commercial use.

---

**Last Updated:** May 2, 2026  
**Version:** 1.0.0
