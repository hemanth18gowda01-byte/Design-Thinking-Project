from datetime import datetime
import json

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel
import requests

from app.config import settings
from app.database import db
from app.utils.security import security

router = APIRouter(prefix="/api/chatbot", tags=["Personalized Doctor AI"])


class ChatRequest(BaseModel):
    patient_id: int
    message: str


def get_user_from_authorization(authorization: str | None) -> int:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Authentication required")

    payload = security.decode_token(authorization.split(" ", 1)[1])
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    return int(payload["sub"])


def ensure_chat_table(cursor):
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS ai_chat_messages (
            id INT AUTO_INCREMENT PRIMARY KEY,
            patient_id INT NOT NULL,
            user_id INT NOT NULL,
            role ENUM('user', 'assistant') NOT NULL,
            message LONGTEXT NOT NULL,
            source VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            INDEX idx_patient_created (patient_id, created_at)
        )
        """
    )


def fetch_patient_context(patient_id: int, user_id: int):
    with db.get_cursor() as cursor:
        ensure_chat_table(cursor)

        cursor.execute(
            """
            SELECT p.*, u.email, u.username
            FROM patients p
            JOIN users u ON p.user_id = u.id
            WHERE p.id = %s AND p.user_id = %s
            """,
            (patient_id, user_id),
        )
        patient = cursor.fetchone()

        if not patient:
            raise HTTPException(status_code=404, detail="Patient record not found for this logged-in account")

        queries = {}

        cursor.execute(
            """
            SELECT heart_rate, spo2, temperature, motion_detected, fall_detected, timestamp
            FROM health_metrics
            WHERE patient_id = %s
            ORDER BY timestamp DESC
            LIMIT 20
            """,
            (patient_id,),
        )
        queries["recent_vitals"] = cursor.fetchall()

        cursor.execute(
            """
            SELECT summary_date, avg_heart_rate, avg_spo2, avg_temperature,
                   max_heart_rate, min_heart_rate, lifestyle_food,
                   unusual_symptoms, diet, health_score, trend, created_at
            FROM daily_health_summary
            WHERE patient_id = %s
            ORDER BY summary_date DESC
            LIMIT 14
            """,
            (patient_id,),
        )
        queries["daily_routine_and_symptoms"] = cursor.fetchall()

        cursor.execute(
            """
            SELECT disease_name, risk_percentage, severity, prediction_date, details
            FROM ml_predictions
            WHERE patient_id = %s
            ORDER BY prediction_date DESC
            LIMIT 10
            """,
            (patient_id,),
        )
        queries["risk_predictions"] = cursor.fetchall()

        cursor.execute(
            """
            SELECT alert_type, message, is_acknowledged, alert_timestamp
            FROM alerts
            WHERE patient_id = %s
            ORDER BY alert_timestamp DESC
            LIMIT 20
            """,
            (patient_id,),
        )
        queries["alerts"] = cursor.fetchall()

        cursor.execute(
            """
            SELECT medicine_name, dosage, frequency, duration, prescribed_by,
                   prescribed_date, description, is_active
            FROM prescriptions
            WHERE patient_id = %s
            ORDER BY prescribed_date DESC
            LIMIT 20
            """,
            (patient_id,),
        )
        queries["prescriptions"] = cursor.fetchall()

        cursor.execute(
            """
            SELECT a.appointment_date, a.status, a.notes, a.ambulance_requested,
                   d.name AS doctor_name, d.specialization,
                   h.hospital_name, h.phone AS hospital_phone, h.address AS hospital_address
            FROM hospital_appointments a
            JOIN doctors d ON a.doctor_id = d.id
            JOIN hospitals h ON a.hospital_id = h.id
            WHERE a.patient_id = %s
            ORDER BY a.appointment_date DESC
            LIMIT 10
            """,
            (patient_id,),
        )
        queries["appointments"] = cursor.fetchall()

        cursor.execute(
            """
            SELECT blood_type, units_needed, urgency, status, request_date
            FROM blood_requests
            WHERE patient_id = %s
            ORDER BY request_date DESC
            LIMIT 10
            """,
            (patient_id,),
        )
        queries["blood_requests"] = cursor.fetchall()

        cursor.execute(
            """
            SELECT name, relationship, phone, email, notification_enabled
            FROM family_members
            WHERE patient_id = %s
            ORDER BY created_at DESC
            LIMIT 10
            """,
            (patient_id,),
        )
        queries["emergency_contacts"] = cursor.fetchall()

        cursor.execute(
            """
            SELECT role, message, source, created_at
            FROM ai_chat_messages
            WHERE patient_id = %s
            ORDER BY created_at DESC
            LIMIT 10
            """,
            (patient_id,),
        )
        queries["recent_ai_chat"] = list(reversed(cursor.fetchall()))

    return {"patient": patient, **queries}


def json_safe(value):
    if isinstance(value, (datetime,)):
        return value.isoformat()
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return str(value)


def build_system_prompt() -> str:
    return """
You are Lisafe Doctor AI, a medically cautious assistant inside a healthcare IoT web app.

Your job:
- Give personalized, practical, doctor-style guidance using the user's saved profile, daily routine, symptoms, vitals, alerts, medicines, appointments, and blood requests.
- Ask 1-3 focused follow-up questions only when needed.
- Mention urgent red flags clearly and early.
- Help the patient decide whether to monitor at home, book an appointment, contact their doctor, or seek emergency care.

Safety rules:
- Do not claim to be a licensed doctor.
- Do not provide a final diagnosis.
- Do not prescribe prescription-only medicine, exact dosages, or medication changes.
- Do not ignore alarming vitals or symptoms.
- For chest pain, severe breathing difficulty, fainting, stroke-like symptoms, confusion, severe bleeding, fall with injury, SpO2 below 90, heart rate below 45 or above 140 at rest, or high fever with severe symptoms: advise immediate emergency care.

Response style:
- Warm, concise, and clinical.
- Use headings: "What I notice", "What to do now", "When to seek urgent care".
- Refer to the patient's actual saved data when relevant.
- End with a short reminder that this is guidance and not a replacement for in-person medical care.
"""


def fallback_response(context, message: str) -> str:
    vitals = context.get("recent_vitals") or []
    latest = vitals[0] if vitals else {}
    symptoms = context.get("daily_routine_and_symptoms") or []
    latest_symptoms = symptoms[0].get("unusual_symptoms") if symptoms else None

    red_flags = []
    heart_rate = latest.get("heart_rate")
    spo2 = latest.get("spo2")
    temperature = latest.get("temperature")

    if heart_rate and (heart_rate < 45 or heart_rate > 140):
        red_flags.append(f"heart rate is {heart_rate} bpm")
    if spo2 and spo2 < 90:
        red_flags.append(f"SpO2 is {spo2}%")
    if temperature and temperature >= 39:
        red_flags.append(f"temperature is {temperature} C")
    if latest.get("fall_detected"):
        red_flags.append("a fall was detected")

    urgent = (
        "Because " + ", ".join(red_flags) + ", seek urgent medical care now if this is happening currently."
        if red_flags else
        "Your latest stored vitals do not show an obvious emergency pattern, but your current symptoms still matter."
    )

    return (
        "What I notice\n"
        f"- {urgent}\n"
        f"- Latest saved vitals: HR {heart_rate or '--'} bpm, SpO2 {spo2 or '--'}%, temperature {temperature or '--'} C.\n"
        f"- Latest saved symptoms/routine note: {latest_symptoms or 'No recent symptom note saved.'}\n\n"
        "What to do now\n"
        "- Rest, hydrate, and recheck your vitals in 10-15 minutes if symptoms are mild.\n"
        "- If symptoms continue, book an appointment from the Hospitals section and share these readings with the doctor.\n"
        "- Keep your daily questionnaire updated so I can give more personalized guidance.\n\n"
        "When to seek urgent care\n"
        "- Chest pain, severe breathlessness, fainting, confusion, blue lips, stroke-like symptoms, severe bleeding, or rapidly worsening symptoms need emergency care.\n\n"
        "I can guide you using your saved data, but I cannot replace an in-person clinician."
    )


def extract_openai_text(data: dict) -> str:
    if data.get("output_text"):
        return data["output_text"]

    parts = []
    for item in data.get("output", []):
        for content in item.get("content", []):
            if content.get("type") in ["output_text", "text"] and content.get("text"):
                parts.append(content["text"])
    return "\n".join(parts).strip()


def call_openai(context: dict, message: str) -> tuple[str | None, str | None]:
    if not settings.OPENAI_API_KEY or settings.OPENAI_API_KEY.startswith("your_"):
        return None, "OPENAI_API_KEY is not configured in backend .env"

    payload = {
        "model": settings.OPENAI_MODEL,
        "input": [
            {"role": "system", "content": build_system_prompt()},
            {
                "role": "user",
                "content": (
                    "Here is the patient's complete saved app context as JSON. "
                    "Use it for personalized medical guidance.\n\n"
                    + json.dumps(context, default=json_safe, ensure_ascii=False)
                    + "\n\nPatient's current message:\n"
                    + message
                ),
            },
        ],
        "temperature": 0.25,
        "max_output_tokens": 700,
    }

    response = requests.post(
        "https://api.openai.com/v1/responses",
        headers={
            "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=30,
    )

    if response.status_code >= 400:
        return None, f"OpenAI API returned {response.status_code}: {response.text[:300]}"

    reply = extract_openai_text(response.json())
    if not reply:
        return None, "OpenAI returned an empty response"

    return reply, None


def call_gemini(context: dict, message: str) -> tuple[str | None, str | None]:
    if not settings.GEMINI_API_KEY or settings.GEMINI_API_KEY.startswith("your_"):
        return None, "GEMINI_API_KEY is not configured in backend .env"

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{settings.GEMINI_MODEL}:generateContent?key={settings.GEMINI_API_KEY}"
    )
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": build_system_prompt()},
                    {
                        "text": (
                            "Here is the patient's complete saved app context as JSON. "
                            "Use it for personalized medical guidance.\n\n"
                            + json.dumps(context, default=json_safe, ensure_ascii=False)
                            + "\n\nPatient's current message:\n"
                            + message
                        )
                    },
                ],
            }
        ],
        "generationConfig": {
            "temperature": 0.25,
            "maxOutputTokens": 700,
        },
    }

    response = requests.post(url, json=payload, timeout=30)
    if response.status_code >= 400:
        return None, f"Gemini API returned {response.status_code}: {response.text[:300]}"

    data = response.json()
    try:
        reply = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (KeyError, IndexError):
        reply = ""

    if not reply:
        return None, "Gemini returned an empty response"

    return reply, None


def save_chat_message(patient_id: int, user_id: int, role: str, message: str, source: str | None = None):
    with db.get_cursor() as cursor:
        ensure_chat_table(cursor)
        cursor.execute(
            """
            INSERT INTO ai_chat_messages (patient_id, user_id, role, message, source)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (patient_id, user_id, role, message, source),
        )


@router.post("/doctor")
async def doctor_chat(request: ChatRequest, authorization: str = Header(default=None)):
    user_id = get_user_from_authorization(authorization)
    context = fetch_patient_context(request.patient_id, user_id)

    save_chat_message(request.patient_id, user_id, "user", request.message, "patient")

    provider_warnings = []
    try:
        openai_reply, openai_warning = call_openai(context, request.message)
        if openai_reply:
            save_chat_message(request.patient_id, user_id, "assistant", openai_reply, "openai")
            return {
                "reply": openai_reply,
                "source": "openai",
                "model": settings.OPENAI_MODEL,
            }
        provider_warnings.append(openai_warning)
    except Exception as exc:
        provider_warnings.append(f"OpenAI error: {str(exc)}")

    try:
        gemini_reply, gemini_warning = call_gemini(context, request.message)
        if gemini_reply:
            save_chat_message(request.patient_id, user_id, "assistant", gemini_reply, "gemini")
            return {
                "reply": gemini_reply,
                "source": "gemini",
                "model": settings.GEMINI_MODEL,
                "warning": "OpenAI unavailable; answered with Gemini.",
                "provider_warnings": provider_warnings,
            }
        provider_warnings.append(gemini_warning)
    except Exception as exc:
        provider_warnings.append(f"Gemini error: {str(exc)}")

    reply = fallback_response(context, request.message)
    save_chat_message(request.patient_id, user_id, "assistant", reply, "local_fallback")
    return {
        "reply": reply,
        "source": "local_fallback",
        "warning": "OpenAI and Gemini were unavailable; answered with local medical safety guidance.",
        "provider_warnings": provider_warnings,
    }


@router.get("/history/{patient_id}")
async def chat_history(patient_id: int, authorization: str = Header(default=None)):
    user_id = get_user_from_authorization(authorization)
    with db.get_cursor() as cursor:
        ensure_chat_table(cursor)
        cursor.execute(
            """
            SELECT role, message, source, created_at
            FROM ai_chat_messages
            WHERE patient_id = %s AND user_id = %s
            ORDER BY created_at ASC
            LIMIT 50
            """,
            (patient_id, user_id),
        )
        return cursor.fetchall()
