from fastapi import APIRouter, Header, HTTPException, status
from typing import List
from app.models.schemas import (
    HospitalCreate, HospitalResponse, HospitalBedCreate, DoctorCreate,
    AppointmentCreate, AppointmentResponse
)
from app.database import db
from app.utils.security import security
from datetime import datetime

router = APIRouter(prefix="/api/hospital", tags=["Hospital"])


def get_user_from_authorization(authorization: str | None):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Authentication required")

    payload = security.decode_token(authorization.split(" ", 1)[1])
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    return int(payload["sub"])

# ==================== HOSPITAL MANAGEMENT ====================

@router.post("/register", response_model=dict)
async def register_hospital(hospital_data: HospitalCreate):
    """Register hospital"""
    try:
        with db.get_cursor() as cursor:
            query = """
                INSERT INTO hospitals (
                    user_id, hospital_name, address, phone, email, city, state,
                    latitude, longitude, website
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                hospital_data.user_id, hospital_data.hospital_name, hospital_data.address,
                hospital_data.phone, hospital_data.email, hospital_data.city, hospital_data.state,
                hospital_data.latitude, hospital_data.longitude, hospital_data.website
            ))
            
            hospital_id = cursor.lastrowid
            
            return {
                "success": True,
                "hospital_id": hospital_id,
                "message": "Hospital registered successfully"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/details/{hospital_id}")
async def get_hospital_details(hospital_id: int):
    """Get hospital details"""
    try:
        with db.get_cursor() as cursor:
            query = "SELECT * FROM hospitals WHERE id = %s"
            cursor.execute(query, (hospital_id,))
            hospital = cursor.fetchone()
            
            if not hospital:
                raise HTTPException(status_code=404, detail="Hospital not found")
            
            return hospital
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/all")
async def get_all_hospitals():
    """Get all hospitals"""
    try:
        with db.get_cursor() as cursor:
            query = """
                SELECT h.*,
                       COALESCE(SUM(b.available_beds), 0) AS available_beds,
                       COALESCE(SUM(CASE WHEN b.bed_type = 'icu' THEN b.available_beds ELSE 0 END), 0) AS icu_beds,
                       COUNT(DISTINCT d.id) AS doctor_count
                FROM hospitals h
                LEFT JOIN hospital_beds b ON b.hospital_id = h.id
                LEFT JOIN doctors d ON d.hospital_id = h.id AND d.is_available = TRUE
                WHERE h.user_id IS NOT NULL
                GROUP BY h.id
                ORDER BY h.updated_at DESC
            """
            cursor.execute(query)
            hospitals = cursor.fetchall()
            
            return hospitals
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/dashboard/{hospital_id}")
async def get_hospital_dashboard(hospital_id: int):
    """Get hospital dashboard counts from database"""
    try:
        with db.get_cursor() as cursor:
            cursor.execute(
                """
                SELECT COALESCE(SUM(available_beds), 0) AS available_beds,
                       COALESCE(SUM(CASE WHEN bed_type = 'icu' THEN available_beds ELSE 0 END), 0) AS icu_beds
                FROM hospital_beds
                WHERE hospital_id = %s
                """,
                (hospital_id,),
            )
            beds = cursor.fetchone()

            cursor.execute(
                "SELECT COUNT(*) AS total_doctors FROM doctors WHERE hospital_id = %s AND is_available = TRUE",
                (hospital_id,),
            )
            doctors = cursor.fetchone()

            cursor.execute(
                """
                SELECT COUNT(*) AS today_appointments
                FROM hospital_appointments
                WHERE hospital_id = %s AND DATE(appointment_date) = CURDATE()
                """,
                (hospital_id,),
            )
            appointments = cursor.fetchone()

            cursor.execute(
                """
                SELECT COUNT(*) AS active_emergencies
                FROM emergency_sessions
                WHERE hospital_id = %s AND status = 'active'
                """,
                (hospital_id,),
            )
            emergencies = cursor.fetchone()

            return {
                "available_beds": beds["available_beds"],
                "icu_beds": beds["icu_beds"],
                "total_doctors": doctors["total_doctors"],
                "today_appointments": appointments["today_appointments"],
                "active_emergencies": emergencies["active_emergencies"],
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/my")
async def get_my_hospital(authorization: str = Header(default=None)):
    """Get hospital record linked to the logged-in email account"""
    user_id = get_user_from_authorization(authorization)
    try:
        with db.get_cursor() as cursor:
            cursor.execute("SELECT * FROM hospitals WHERE user_id = %s LIMIT 1", (user_id,))
            hospital = cursor.fetchone()
            if not hospital:
                return {"message": "No hospital record yet", "user_id": user_id}
            return hospital
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/my")
async def upsert_my_hospital(hospital_data: dict, authorization: str = Header(default=None)):
    """Create or update hospital details for the logged-in email account"""
    user_id = get_user_from_authorization(authorization)
    try:
        with db.get_cursor() as cursor:
            cursor.execute("SELECT id FROM hospitals WHERE user_id = %s LIMIT 1", (user_id,))
            hospital = cursor.fetchone()

            values = (
                hospital_data.get("hospital_name"),
                hospital_data.get("address"),
                hospital_data.get("phone"),
                hospital_data.get("email"),
                hospital_data.get("city"),
                hospital_data.get("state"),
                hospital_data.get("latitude"),
                hospital_data.get("longitude"),
                hospital_data.get("website"),
            )

            if hospital:
                cursor.execute(
                    """
                    UPDATE hospitals
                    SET hospital_name = %s, address = %s, phone = %s, email = %s,
                        city = %s, state = %s, latitude = %s, longitude = %s,
                        website = %s
                    WHERE id = %s
                    """,
                    (*values, hospital["id"]),
                )
                hospital_id = hospital["id"]
            else:
                cursor.execute(
                    """
                    INSERT INTO hospitals (
                        user_id, hospital_name, address, phone, email, city, state,
                        latitude, longitude, website
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (user_id, *values),
                )
                hospital_id = cursor.lastrowid

            return {
                "success": True,
                "hospital_id": hospital_id,
                "message": "Hospital details saved to this email account"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== HOSPITAL BEDS ====================

@router.post("/beds", response_model=dict)
async def add_hospital_bed(bed_data: HospitalBedCreate):
    """Add hospital bed"""
    try:
        with db.get_cursor() as cursor:
            # Check if bed type already exists
            check_query = """
                SELECT id FROM hospital_beds
                WHERE hospital_id = %s AND bed_type = %s
            """
            cursor.execute(check_query, (bed_data.hospital_id, bed_data.bed_type))
            
            if cursor.fetchone():
                # Update existing
                update_query = """
                    UPDATE hospital_beds
                    SET total_beds = %s, available_beds = %s, price_per_day = %s
                    WHERE hospital_id = %s AND bed_type = %s
                """
                cursor.execute(update_query, (
                    bed_data.total_beds, bed_data.available_beds, bed_data.price_per_day,
                    bed_data.hospital_id, bed_data.bed_type
                ))
                return {"success": True, "message": "Hospital bed updated"}
            else:
                # Insert new
                query = """
                    INSERT INTO hospital_beds (hospital_id, bed_type, total_beds, available_beds, price_per_day)
                    VALUES (%s, %s, %s, %s, %s)
                """
                cursor.execute(query, (
                    bed_data.hospital_id, bed_data.bed_type, bed_data.total_beds,
                    bed_data.available_beds, bed_data.price_per_day
                ))
                
                return {"success": True, "message": "Hospital bed added"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/beds/{hospital_id}")
async def get_hospital_beds(hospital_id: int):
    """Get hospital beds"""
    try:
        with db.get_cursor() as cursor:
            query = "SELECT * FROM hospital_beds WHERE hospital_id = %s"
            cursor.execute(query, (hospital_id,))
            beds = cursor.fetchall()
            
            return beds
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== DOCTORS ====================

@router.post("/doctors", response_model=dict)
async def add_doctor(doctor_data: DoctorCreate):
    """Add doctor to hospital"""
    try:
        with db.get_cursor() as cursor:
            query = """
                INSERT INTO doctors (
                    hospital_id, name, specialization, phone, email,
                    consultation_fee, treatment_fee, operation_fee
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                doctor_data.hospital_id, doctor_data.name, doctor_data.specialization,
                doctor_data.phone, doctor_data.email, doctor_data.consultation_fee,
                doctor_data.treatment_fee, doctor_data.operation_fee
            ))
            
            doctor_id = cursor.lastrowid
            
            return {
                "success": True,
                "doctor_id": doctor_id,
                "message": "Doctor added successfully"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/doctors/{hospital_id}")
async def get_hospital_doctors(hospital_id: int):
    """Get hospital doctors"""
    try:
        with db.get_cursor() as cursor:
            query = "SELECT * FROM doctors WHERE hospital_id = %s AND is_available = TRUE"
            cursor.execute(query, (hospital_id,))
            doctors = cursor.fetchall()
            
            return doctors
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/appointments/hospital/{hospital_id}")
async def get_hospital_appointments(hospital_id: int):
    """Get appointments for a hospital"""
    try:
        with db.get_cursor() as cursor:
            query = """
                SELECT a.*, p.first_name, p.last_name, d.name AS doctor_name
                FROM hospital_appointments a
                JOIN patients p ON a.patient_id = p.id
                JOIN doctors d ON a.doctor_id = d.id
                WHERE a.hospital_id = %s
                ORDER BY a.appointment_date DESC
            """
            cursor.execute(query, (hospital_id,))
            return cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== APPOINTMENTS ====================

@router.post("/appointments", response_model=dict)
async def book_appointment(appointment: AppointmentCreate):
    """Book hospital appointment"""
    try:
        with db.get_cursor() as cursor:
            query = """
                INSERT INTO hospital_appointments (
                    patient_id, doctor_id, hospital_id, appointment_date,
                    notes, ambulance_requested, status
                ) VALUES (%s, %s, %s, %s, %s, %s, 'scheduled')
            """
            cursor.execute(query, (
                appointment.patient_id, appointment.doctor_id, appointment.hospital_id,
                appointment.appointment_date, appointment.notes, appointment.ambulance_requested
            ))
            
            appointment_id = cursor.lastrowid
            
            # If ambulance requested, create emergency session
            if appointment.ambulance_requested:
                emergency_query = """
                    INSERT INTO emergency_sessions (
                        patient_id, hospital_id, emergency_type, ambulance_dispatched
                    ) VALUES (%s, %s, 'transport_request', TRUE)
                """
                cursor.execute(emergency_query, (appointment.patient_id, appointment.hospital_id))
            
            return {
                "success": True,
                "appointment_id": appointment_id,
                "message": "Appointment booked successfully"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/appointments/{patient_id}")
async def get_patient_appointments(patient_id: int):
    """Get patient appointments"""
    try:
        with db.get_cursor() as cursor:
            query = """
                SELECT a.*, d.name as doctor_name, d.specialization,
                       h.hospital_name, h.address, h.phone
                FROM hospital_appointments a
                JOIN doctors d ON a.doctor_id = d.id
                JOIN hospitals h ON a.hospital_id = h.id
                WHERE a.patient_id = %s
                ORDER BY a.appointment_date DESC
            """
            cursor.execute(query, (patient_id,))
            appointments = cursor.fetchall()
            
            return appointments
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/appointments/{appointment_id}/status")
async def update_appointment_status(appointment_id: int, status: str):
    """Update appointment status"""
    try:
        with db.get_cursor() as cursor:
            query = """
                UPDATE hospital_appointments
                SET status = %s
                WHERE id = %s
            """
            cursor.execute(query, (status, appointment_id))
            
            return {"success": True, "message": "Appointment status updated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== EMERGENCY ====================

@router.post("/emergency/dispatch")
async def dispatch_ambulance(payload: dict):
    """Dispatch ambulance for emergency"""
    try:
        patient_id = payload.get("patient_id")
        hospital_id = payload.get("hospital_id")
        emergency_type = payload.get("emergency_type", "emergency")

        with db.get_cursor() as cursor:
            # Create emergency session
            query = """
                INSERT INTO emergency_sessions (
                    patient_id, hospital_id, emergency_type, ambulance_dispatched, status
                ) VALUES (%s, %s, %s, TRUE, 'active')
            """
            cursor.execute(query, (patient_id, hospital_id, emergency_type))
            
            emergency_id = cursor.lastrowid
            
            # Notify family members
            notify_query = """
                SELECT phone, email FROM family_members
                WHERE patient_id = %s AND notification_enabled = TRUE
            """
            cursor.execute(notify_query, (patient_id,))
            family_members = cursor.fetchall()
            
            # TODO: Send SMS/Email notifications
            
            return {
                "success": True,
                "emergency_id": emergency_id,
                "message": "Ambulance dispatched",
                "notified_contacts": len(family_members)
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/appointments/{appointment_id}")
async def update_appointment_status_body(appointment_id: int, payload: dict):
    """Update appointment status from JSON body"""
    try:
        status_value = payload.get("status")
        if status_value not in ["scheduled", "completed", "cancelled"]:
            raise HTTPException(status_code=400, detail="Invalid appointment status")

        with db.get_cursor() as cursor:
            query = """
                UPDATE hospital_appointments
                SET status = %s
                WHERE id = %s
            """
            cursor.execute(query, (status_value, appointment_id))

            return {"success": True, "message": "Appointment status updated"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/emergency/hospital/{hospital_id}")
async def get_hospital_emergencies(hospital_id: int):
    """Get active emergencies for hospital"""
    try:
        with db.get_cursor() as cursor:
            query = """
                SELECT e.*, p.first_name, p.last_name, p.phone
                FROM emergency_sessions e
                JOIN patients p ON e.patient_id = p.id
                WHERE e.hospital_id = %s
                ORDER BY e.created_at DESC
            """
            cursor.execute(query, (hospital_id,))
            return cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/patients")
async def get_patient_records():
    """Get patient records with latest health metrics for hospital view"""
    try:
        with db.get_cursor() as cursor:
            query = """
                SELECT p.id, p.first_name, p.last_name, p.age, p.gender, p.phone,
                       p.medical_history, p.allergies, p.created_at,
                       hm.heart_rate, hm.spo2, hm.temperature, hm.timestamp AS last_metric_at
                FROM patients p
                LEFT JOIN health_metrics hm ON hm.id = (
                    SELECT id FROM health_metrics
                    WHERE patient_id = p.id
                    ORDER BY timestamp DESC
                    LIMIT 1
                )
                ORDER BY p.created_at DESC
            """
            cursor.execute(query)
            return cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/emergency/{emergency_id}")
async def get_emergency_status(emergency_id: int):
    """Get emergency session status"""
    try:
        with db.get_cursor() as cursor:
            query = "SELECT * FROM emergency_sessions WHERE id = %s"
            cursor.execute(query, (emergency_id,))
            emergency = cursor.fetchone()
            
            if not emergency:
                raise HTTPException(status_code=404, detail="Emergency session not found")
            
            return emergency
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
