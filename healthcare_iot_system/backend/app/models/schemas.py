from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime, date

# ==================== USER MODELS ====================

class UserBase(BaseModel):
    username: str
    email: EmailStr
    user_type: str  # 'patient', 'hospital', 'pharmacy'

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== PATIENT MODELS ====================

class PatientBase(BaseModel):
    first_name: str
    last_name: str
    age: Optional[int] = None
    gender: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    medical_history: Optional[str] = None
    allergies: Optional[str] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None

class PatientCreate(PatientBase):
    user_id: int

class PatientUpdate(PatientBase):
    pass

class PatientResponse(PatientBase):
    id: int
    user_id: int
    device_connected: bool
    device_id: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== HEALTH METRICS MODELS ====================

class HealthMetricCreate(BaseModel):
    patient_id: int
    heart_rate: Optional[int] = None
    spo2: Optional[int] = None
    ecg_data: Optional[dict] = None
    temperature: Optional[float] = None
    motion_detected: Optional[bool] = False
    fall_detected: Optional[bool] = False

class HealthMetricResponse(HealthMetricCreate):
    id: int
    timestamp: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== DAILY HEALTH SUMMARY MODELS ====================

class DailyHealthSummaryBase(BaseModel):
    avg_heart_rate: Optional[int] = None
    avg_spo2: Optional[int] = None
    avg_temperature: Optional[float] = None
    max_heart_rate: Optional[int] = None
    min_heart_rate: Optional[int] = None
    lifestyle_food: Optional[str] = None
    unusual_symptoms: Optional[str] = None
    diet: Optional[str] = None

class LifestyleQuestionnaire(BaseModel):
    patient_id: int
    lifestyle_food: str
    unusual_symptoms: str
    diet: str

class DailyHealthSummaryResponse(DailyHealthSummaryBase):
    id: int
    patient_id: int
    summary_date: date
    health_score: Optional[int]
    trend: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== ML PREDICTION MODELS ====================

class MLPredictionBase(BaseModel):
    disease_name: str
    risk_percentage: float
    severity: str  # 'low', 'medium', 'high', 'critical'
    details: Optional[str] = None

class MLPredictionCreate(MLPredictionBase):
    patient_id: int

class MLPredictionResponse(MLPredictionBase):
    id: int
    patient_id: int
    prediction_date: datetime
    
    class Config:
        from_attributes = True

# ==================== ALERT MODELS ====================

class AlertBase(BaseModel):
    alert_type: str  # 'emergency', 'warning', 'info'
    message: str

class AlertCreate(AlertBase):
    patient_id: int

class AlertResponse(AlertBase):
    id: int
    patient_id: int
    is_acknowledged: bool
    alert_timestamp: datetime
    
    class Config:
        from_attributes = True

# ==================== PRESCRIPTION MODELS ====================

class PrescriptionBase(BaseModel):
    medicine_name: str
    dosage: Optional[str] = None
    frequency: Optional[str] = None
    duration: Optional[str] = None
    prescribed_by: Optional[str] = None
    prescribed_date: Optional[date] = None
    description: Optional[str] = None

class PrescriptionCreate(PrescriptionBase):
    patient_id: int

class PrescriptionResponse(PrescriptionBase):
    id: int
    patient_id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== FAMILY MEMBER MODELS ====================

class FamilyMemberBase(BaseModel):
    name: str
    relationship: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None

class FamilyMemberCreate(FamilyMemberBase):
    patient_id: int

class FamilyMemberResponse(FamilyMemberBase):
    id: int
    patient_id: int
    notification_enabled: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== HOSPITAL MODELS ====================

class HospitalBase(BaseModel):
    hospital_name: str
    address: str
    phone: Optional[str] = None
    email: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    website: Optional[str] = None

class HospitalCreate(HospitalBase):
    user_id: int

class HospitalResponse(HospitalBase):
    id: int
    user_id: int
    ambulance_available: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== HOSPITAL BED MODELS ====================

class HospitalBedBase(BaseModel):
    bed_type: str  # 'general', 'semi_special', 'special', 'icu'
    total_beds: int
    available_beds: int
    price_per_day: float

class HospitalBedCreate(HospitalBedBase):
    hospital_id: int

class HospitalBedResponse(HospitalBedBase):
    id: int
    hospital_id: int
    
    class Config:
        from_attributes = True

# ==================== DOCTOR MODELS ====================

class DoctorBase(BaseModel):
    name: str
    specialization: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    consultation_fee: Optional[float] = None
    treatment_fee: Optional[float] = None
    operation_fee: Optional[float] = None

class DoctorCreate(DoctorBase):
    hospital_id: int

class DoctorResponse(DoctorBase):
    id: int
    hospital_id: int
    is_available: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== APPOINTMENT MODELS ====================

class AppointmentBase(BaseModel):
    appointment_date: datetime
    notes: Optional[str] = None
    ambulance_requested: Optional[bool] = False

class AppointmentCreate(AppointmentBase):
    patient_id: int
    doctor_id: int
    hospital_id: int

class AppointmentResponse(AppointmentBase):
    id: int
    patient_id: int
    doctor_id: int
    hospital_id: int
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== PHARMACY MODELS ====================

class PharmacyBase(BaseModel):
    pharmacy_name: str
    address: str
    phone: Optional[str] = None
    email: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    website: Optional[str] = None

class PharmacyCreate(PharmacyBase):
    user_id: int

class PharmacyResponse(PharmacyBase):
    id: int
    user_id: int
    delivery_available: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== MEDICINE INVENTORY MODELS ====================

class MedicineInventoryBase(BaseModel):
    medicine_name: str
    generic_name: Optional[str] = None
    dosage: Optional[str] = None
    quantity: int
    price: float
    manufacturer: Optional[str] = None
    expiry_date: Optional[date] = None

class MedicineInventoryCreate(MedicineInventoryBase):
    pharmacy_id: int

class MedicineInventoryResponse(MedicineInventoryBase):
    id: int
    pharmacy_id: int
    
    class Config:
        from_attributes = True

# ==================== BLOOD BANK MODELS ====================

class BloodBankBase(BaseModel):
    blood_type: str
    units_available: int
    collection_date: Optional[date] = None
    expiry_date: Optional[date] = None
    donor_name: Optional[str] = None
    donor_phone: Optional[str] = None

class BloodBankCreate(BloodBankBase):
    pharmacy_id: int

class BloodBankResponse(BloodBankBase):
    id: int
    pharmacy_id: int
    
    class Config:
        from_attributes = True

# ==================== BLOOD REQUEST MODELS ====================

class BloodRequestBase(BaseModel):
    blood_type: str
    units_needed: int
    urgency: str  # 'routine', 'urgent', 'emergency'

class BloodRequestCreate(BloodRequestBase):
    patient_id: int

class BloodRequestResponse(BloodRequestBase):
    id: int
    patient_id: int
    status: str
    request_date: datetime
    
    class Config:
        from_attributes = True
