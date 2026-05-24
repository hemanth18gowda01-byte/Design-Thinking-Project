from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from app.database import db
from app.utils.ml_model import ml_model
from datetime import datetime

router = APIRouter(prefix="/api/iot", tags=["IoT Devices"])

class DeviceData(BaseModel):
    patient_id: int
    device_id: Optional[str] = None
    heart_rate: Optional[int] = None
    spo2: Optional[int] = None
    temperature: Optional[float] = None
    ecg_data: Optional[dict] = None
    fall_detected: Optional[bool] = False
    motion_detected: Optional[bool] = False

class DeviceRegistration(BaseModel):
    patient_id: int
    device_id: str
    device_type: str  # 'smartwatch', 'chest_strap', 'thermometer', etc.

# ==================== DEVICE REGISTRATION ====================

@router.post("/device/register")
async def register_device(registration: DeviceRegistration):
    """Register IoT device for patient"""
    try:
        with db.get_cursor() as cursor:
            # Update patient with device info
            query = """
                UPDATE patients
                SET device_connected = TRUE, device_id = %s
                WHERE id = %s
            """
            cursor.execute(query, (registration.device_id, registration.patient_id))
            
            return {
                "success": True,
                "device_id": registration.device_id,
                "message": "Device registered successfully"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/device/unregister")
async def unregister_device(patient_id: int):
    """Unregister IoT device"""
    try:
        with db.get_cursor() as cursor:
            query = """
                UPDATE patients
                SET device_connected = FALSE, device_id = NULL
                WHERE id = %s
            """
            cursor.execute(query, (patient_id,))
            
            return {
                "success": True,
                "message": "Device unregistered"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== REAL-TIME DATA COLLECTION ====================

@router.post("/data/collect")
async def collect_device_data(data: DeviceData):
    """Collect real-time data from IoT device"""
    try:
        with db.get_cursor() as cursor:
            # Insert health metric
            query = """
                INSERT INTO health_metrics (
                    patient_id, heart_rate, spo2, ecg_data, temperature,
                    motion_detected, fall_detected, timestamp
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())
            """
            cursor.execute(query, (
                data.patient_id,
                data.heart_rate,
                data.spo2,
                str(data.ecg_data) if data.ecg_data else None,
                data.temperature,
                data.motion_detected,
                data.fall_detected
            ))
            
            metric_id = cursor.lastrowid
            
            # Analyze metrics for immediate alerts
            analysis = ml_model.analyze_real_time_metrics(data.patient_id)
            
            # Create alerts if necessary
            if analysis['risk_level'] in ['high', 'critical'] and analysis.get('alerts'):
                for alert_msg in analysis['alerts']:
                    alert_type = 'emergency' if analysis['risk_level'] == 'critical' else 'warning'
                    alert_query = """
                        INSERT INTO alerts (patient_id, alert_type, message, alert_timestamp)
                        VALUES (%s, %s, %s, NOW())
                    """
                    cursor.execute(alert_query, (data.patient_id, alert_type, alert_msg))
                    
                    # Handle critical emergency
                    if analysis['risk_level'] == 'critical':
                        # Get patient's emergency contacts
                        family_query = """
                            SELECT phone, email FROM family_members
                            WHERE patient_id = %s AND notification_enabled = TRUE
                        """
                        cursor.execute(family_query, (data.patient_id,))
                        family_members = cursor.fetchall()
                        
                        # TODO: Send emergency notifications to family members
            
            return {
                "success": True,
                "metric_id": metric_id,
                "risk_level": analysis['risk_level'],
                "alerts": analysis.get('alerts', []),
                "timestamp": datetime.now().isoformat()
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/data/latest/{patient_id}")
async def get_latest_data(patient_id: int):
    """Get latest sensor data for patient"""
    try:
        with db.get_cursor() as cursor:
            query = """
                SELECT * FROM health_metrics
                WHERE patient_id = %s
                ORDER BY timestamp DESC
                LIMIT 1
            """
            cursor.execute(query, (patient_id,))
            data = cursor.fetchone()
            
            if not data:
                return {"message": "No data available"}
            
            return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/data/stream/{patient_id}")
async def get_data_stream(patient_id: int, minutes: int = 60):
    """Get data stream for past N minutes"""
    try:
        with db.get_cursor() as cursor:
            query = """
                SELECT * FROM health_metrics
                WHERE patient_id = %s AND timestamp >= DATE_SUB(NOW(), INTERVAL %s MINUTE)
                ORDER BY timestamp ASC
            """
            cursor.execute(query, (patient_id, minutes))
            data = cursor.fetchall()
            
            return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== DEVICE HEARTBEAT ====================

@router.post("/device/heartbeat")
async def device_heartbeat(patient_id: int, device_id: str):
    """Device heartbeat/ping to confirm connection"""
    try:
        with db.get_cursor() as cursor:
            # Update patient last activity
            query = """
                UPDATE patients
                SET updated_at = NOW()
                WHERE id = %s AND device_id = %s
            """
            cursor.execute(query, (patient_id, device_id))
            
            return {
                "success": True,
                "message": "Heartbeat received",
                "timestamp": datetime.now().isoformat()
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== DEVICE STATUS ====================

@router.get("/device/status/{patient_id}")
async def get_device_status(patient_id: int):
    """Get device connection status"""
    try:
        with db.get_cursor() as cursor:
            query = """
                SELECT id, device_connected, device_id, updated_at
                FROM patients
                WHERE id = %s
            """
            cursor.execute(query, (patient_id,))
            patient = cursor.fetchone()
            
            if not patient:
                raise HTTPException(status_code=404, detail="Patient not found")
            
            # Check if device data is recent (within 5 minutes)
            is_online = False
            if patient['device_connected'] and patient['updated_at']:
                from datetime import datetime, timedelta
                time_diff = datetime.now() - patient['updated_at']
                is_online = time_diff < timedelta(minutes=5)
            
            return {
                "patient_id": patient_id,
                "device_id": patient['device_id'],
                "connected": patient['device_connected'],
                "online": is_online,
                "last_update": patient['updated_at'].isoformat() if patient['updated_at'] else None
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
