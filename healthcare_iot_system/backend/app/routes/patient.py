from fastapi import APIRouter, Header, HTTPException, status
from typing import List, Optional
from app.models.schemas import (
    PatientCreate, PatientResponse, HealthMetricCreate, HealthMetricResponse,
    DailyHealthSummaryResponse, MLPredictionResponse, AlertResponse,
    FamilyMemberCreate, FamilyMemberResponse, PrescriptionCreate, PrescriptionResponse,
    LifestyleQuestionnaire
)
from app.database import db
from app.utils.ml_model import ml_model
from app.utils.security import security
from datetime import datetime, date

router = APIRouter(prefix="/api/patient", tags=["Patient"])


def get_user_from_authorization(authorization: str | None):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Authentication required")

    payload = security.decode_token(authorization.split(" ", 1)[1])
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    return int(payload["sub"])

# ==================== PATIENT MANAGEMENT ====================

@router.post("/register", response_model=dict)
async def register_patient(patient_data: PatientCreate):
    """Register/create patient profile"""
    try:
        with db.get_cursor() as cursor:
            query = """
                INSERT INTO patients (
                    user_id, first_name, last_name, age, gender, phone, address,
                    medical_history, allergies, emergency_contact_name, emergency_contact_phone
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                patient_data.user_id, patient_data.first_name, patient_data.last_name,
                patient_data.age, patient_data.gender, patient_data.phone, patient_data.address,
                patient_data.medical_history, patient_data.allergies,
                patient_data.emergency_contact_name, patient_data.emergency_contact_phone
            ))
            
            patient_id = cursor.lastrowid
            
            return {
                "success": True,
                "message": "Patient profile created successfully",
                "patient_id": patient_id
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/profile/{patient_id}", response_model=dict)
async def get_patient_profile(patient_id: int):
    """Get patient profile"""
    try:
        with db.get_cursor() as cursor:
            query = "SELECT * FROM patients WHERE id = %s"
            cursor.execute(query, (patient_id,))
            patient = cursor.fetchone()
            
            if not patient:
                raise HTTPException(status_code=404, detail="Patient not found")
            
            return patient
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/my", response_model=dict)
async def get_my_patient(authorization: str = Header(default=None)):
    """Get or create patient profile linked to the logged-in email account"""
    user_id = get_user_from_authorization(authorization)
    try:
        with db.get_cursor() as cursor:
            cursor.execute("SELECT username, email FROM users WHERE id = %s", (user_id,))
            user = cursor.fetchone()

            cursor.execute("SELECT * FROM patients WHERE user_id = %s LIMIT 1", (user_id,))
            patient = cursor.fetchone()

            if not patient:
                first_name = (user["username"] if user else "New").split("_")[0].title()
                cursor.execute(
                    """
                    INSERT INTO patients (
                        user_id, first_name, last_name, age, gender, phone, address,
                        medical_history, allergies, emergency_contact_name,
                        emergency_contact_phone, device_connected, device_id
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, TRUE, %s)
                    """,
                    (
                        user_id,
                        first_name,
                        "Patient",
                        25,
                        "M",
                        "",
                        "",
                        "",
                        "",
                        "",
                        "",
                        "mock_device_001",
                    ),
                )
                patient_id = cursor.lastrowid

                cursor.execute(
                    """
                    INSERT INTO health_metrics (
                        patient_id, heart_rate, spo2, temperature,
                        motion_detected, fall_detected, timestamp
                    )
                    VALUES
                        (%s, 82, 98, 36.8, TRUE, FALSE, NOW()),
                        (%s, 88, 97, 37.0, TRUE, FALSE, DATE_SUB(NOW(), INTERVAL 10 MINUTE)),
                        (%s, 122, 93, 37.8, TRUE, FALSE, DATE_SUB(NOW(), INTERVAL 20 MINUTE))
                    """,
                    (patient_id, patient_id, patient_id),
                )

                cursor.execute("SELECT * FROM patients WHERE id = %s", (patient_id,))
                patient = cursor.fetchone()

            return patient
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/profile/{patient_id}")
async def update_patient_profile(patient_id: int, patient_data: dict):
    """Update patient profile"""
    try:
        with db.get_cursor() as cursor:
            fields = []
            values = []
            
            for key, value in patient_data.items():
                if value is not None:
                    fields.append(f"{key} = %s")
                    values.append(value)
            
            if not fields:
                return {"message": "No fields to update"}
            
            values.append(patient_id)
            query = f"UPDATE patients SET {', '.join(fields)} WHERE id = %s"
            cursor.execute(query, values)
            
            return {"success": True, "message": "Patient profile updated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== HEALTH METRICS ====================

@router.post("/health-metrics", response_model=dict)
async def create_health_metric(metric: HealthMetricCreate):
    """Create/record health metric from IoT device"""
    try:
        with db.get_cursor() as cursor:
            query = """
                INSERT INTO health_metrics (
                    patient_id, heart_rate, spo2, ecg_data, temperature,
                    motion_detected, fall_detected
                ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                metric.patient_id, metric.heart_rate, metric.spo2,
                str(metric.ecg_data) if metric.ecg_data else None,
                metric.temperature, metric.motion_detected, metric.fall_detected
            ))
            
            metric_id = cursor.lastrowid
            
            # Analyze metrics for alerts
            analysis = ml_model.analyze_real_time_metrics(metric.patient_id)
            
            # Create alerts if needed
            if analysis['risk_level'] in ['high', 'critical'] and analysis.get('alerts'):
                for alert_msg in analysis['alerts']:
                    alert_query = """
                        INSERT INTO alerts (patient_id, alert_type, message)
                        VALUES (%s, %s, %s)
                    """
                    alert_type = 'emergency' if analysis['risk_level'] == 'critical' else 'warning'
                    cursor.execute(alert_query, (metric.patient_id, alert_type, alert_msg))
            
            return {
                "success": True,
                "metric_id": metric_id,
                "analysis": analysis
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health-metrics/{patient_id}")
async def get_health_metrics(patient_id: int, limit: int = 100):
    """Get health metrics for patient"""
    try:
        with db.get_cursor() as cursor:
            query = """
                SELECT * FROM health_metrics
                WHERE patient_id = %s
                ORDER BY timestamp DESC
                LIMIT %s
            """
            cursor.execute(query, (patient_id, limit))
            metrics = cursor.fetchall()
            
            return metrics
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== DAILY HEALTH SUMMARY ====================

@router.post("/daily-questionnaire")
async def submit_daily_questionnaire(questionnaire: LifestyleQuestionnaire):
    """Submit daily 8pm health questionnaire"""
    try:
        with db.get_cursor() as cursor:
            # Get today's health metrics
            metrics_query = """
                SELECT AVG(heart_rate) as avg_hr, AVG(spo2) as avg_spo2, AVG(temperature) as avg_temp,
                       MAX(heart_rate) as max_hr, MIN(heart_rate) as min_hr
                FROM health_metrics
                WHERE patient_id = %s AND DATE(timestamp) = CURDATE()
            """
            cursor.execute(metrics_query, (questionnaire.patient_id,))
            metrics = cursor.fetchone()
            
            # Calculate health score
            health_score = ml_model.calculate_health_score(questionnaire.patient_id)
            
            # Determine trend
            trend = "stable"
            
            # Insert daily summary
            summary_query = """
                INSERT INTO daily_health_summary (
                    patient_id, summary_date, avg_heart_rate, avg_spo2, avg_temperature,
                    max_heart_rate, min_heart_rate, lifestyle_food, unusual_symptoms,
                    diet, health_score, trend
                ) VALUES (%s, CURDATE(), %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(summary_query, (
                questionnaire.patient_id,
                int(metrics['avg_hr']) if metrics['avg_hr'] else None,
                int(metrics['avg_spo2']) if metrics['avg_spo2'] else None,
                float(metrics['avg_temp']) if metrics['avg_temp'] else None,
                int(metrics['max_hr']) if metrics['max_hr'] else None,
                int(metrics['min_hr']) if metrics['min_hr'] else None,
                questionnaire.lifestyle_food,
                questionnaire.unusual_symptoms,
                questionnaire.diet,
                health_score,
                trend
            ))
            
            return {
                "success": True,
                "message": "Daily summary recorded",
                "health_score": health_score
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/daily-summary/{patient_id}")
async def get_daily_summary(patient_id: int, days: int = 30):
    """Get daily health summary for past days"""
    try:
        with db.get_cursor() as cursor:
            query = """
                SELECT * FROM daily_health_summary
                WHERE patient_id = %s AND summary_date >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
                ORDER BY summary_date DESC
            """
            cursor.execute(query, (patient_id, days))
            summaries = cursor.fetchall()
            
            return summaries
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== PREDICTIONS ====================

@router.get("/predictions/{patient_id}")
async def get_disease_predictions(patient_id: int):
    """Get disease risk predictions"""
    try:
        predictions = ml_model.predict_disease_risk(patient_id)
        
        # Store predictions in database
        with db.get_cursor() as cursor:
            for pred in predictions:
                query = """
                    INSERT INTO ml_predictions (patient_id, disease_name, risk_percentage, severity)
                    VALUES (%s, %s, %s, %s)
                """
                cursor.execute(query, (
                    patient_id,
                    pred['disease_name'],
                    pred['risk_percentage'],
                    pred['severity']
                ))
        
        return predictions
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== ALERTS ====================

@router.get("/alerts/{patient_id}")
async def get_alerts(patient_id: int):
    """Get patient alerts"""
    try:
        with db.get_cursor() as cursor:
            query = """
                SELECT * FROM alerts
                WHERE patient_id = %s
                ORDER BY alert_timestamp DESC
                LIMIT 50
            """
            cursor.execute(query, (patient_id,))
            alerts = cursor.fetchall()
            
            return alerts
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: int):
    """Acknowledge an alert"""
    try:
        with db.get_cursor() as cursor:
            query = """
                UPDATE alerts
                SET is_acknowledged = TRUE, acknowledged_at = NOW()
                WHERE id = %s
            """
            cursor.execute(query, (alert_id,))
            
            return {"success": True, "message": "Alert acknowledged"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== FAMILY MEMBERS ====================

@router.post("/family-members", response_model=dict)
async def add_family_member(family_member: FamilyMemberCreate):
    """Add family member for emergency notifications"""
    try:
        with db.get_cursor() as cursor:
            query = """
                INSERT INTO family_members (patient_id, name, relationship, phone, email)
                VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                family_member.patient_id, family_member.name, family_member.relationship,
                family_member.phone, family_member.email
            ))
            
            member_id = cursor.lastrowid
            
            return {
                "success": True,
                "member_id": member_id,
                "message": "Family member added"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/family-members/{patient_id}")
async def get_family_members(patient_id: int):
    """Get patient's family members"""
    try:
        with db.get_cursor() as cursor:
            query = "SELECT * FROM family_members WHERE patient_id = %s"
            cursor.execute(query, (patient_id,))
            members = cursor.fetchall()
            
            return members
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/family-members/{member_id}")
async def remove_family_member(member_id: int):
    """Remove family member"""
    try:
        with db.get_cursor() as cursor:
            query = "DELETE FROM family_members WHERE id = %s"
            cursor.execute(query, (member_id,))
            
            return {"success": True, "message": "Family member removed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== PRESCRIPTIONS ====================

@router.get("/prescriptions/{patient_id}")
async def get_prescriptions(patient_id: int):
    """Get patient prescriptions"""
    try:
        with db.get_cursor() as cursor:
            query = """
                SELECT * FROM prescriptions
                WHERE patient_id = %s AND is_active = TRUE
                ORDER BY prescribed_date DESC
            """
            cursor.execute(query, (patient_id,))
            prescriptions = cursor.fetchall()
            
            return prescriptions
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health-score/{patient_id}")
async def get_health_score(patient_id: int):
    """Get current health score"""
    try:
        health_score = ml_model.calculate_health_score(patient_id)
        
        return {
            "patient_id": patient_id,
            "health_score": health_score,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
