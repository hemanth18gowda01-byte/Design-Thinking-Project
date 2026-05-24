from fastapi import APIRouter, Header, HTTPException, status
from typing import List
from app.models.schemas import (
    PharmacyCreate, PharmacyResponse, MedicineInventoryCreate,
    BloodBankCreate, BloodRequestCreate
)
from app.database import db
from app.utils.security import security
from datetime import datetime

router = APIRouter(prefix="/api/pharmacy", tags=["Pharmacy"])


def get_user_from_authorization(authorization: str | None):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Authentication required")

    payload = security.decode_token(authorization.split(" ", 1)[1])
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    return int(payload["sub"])


def get_my_pharmacy_id(cursor, user_id: int):
    cursor.execute("SELECT id FROM pharmacies WHERE user_id = %s LIMIT 1", (user_id,))
    pharmacy = cursor.fetchone()
    if not pharmacy:
        raise HTTPException(status_code=400, detail="Create pharmacy organization details first")
    return pharmacy["id"]

# ==================== PHARMACY MANAGEMENT ====================

@router.post("/register", response_model=dict)
async def register_pharmacy(pharmacy_data: PharmacyCreate):
    """Register pharmacy"""
    try:
        with db.get_cursor() as cursor:
            query = """
                INSERT INTO pharmacies (
                    user_id, pharmacy_name, address, phone, email, city, state,
                    latitude, longitude, website
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                pharmacy_data.user_id, pharmacy_data.pharmacy_name, pharmacy_data.address,
                pharmacy_data.phone, pharmacy_data.email, pharmacy_data.city, pharmacy_data.state,
                pharmacy_data.latitude, pharmacy_data.longitude, pharmacy_data.website
            ))
            
            pharmacy_id = cursor.lastrowid
            
            return {
                "success": True,
                "pharmacy_id": pharmacy_id,
                "message": "Pharmacy registered successfully"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/details/{pharmacy_id}")
async def get_pharmacy_details(pharmacy_id: int):
    """Get pharmacy details"""
    try:
        with db.get_cursor() as cursor:
            query = "SELECT * FROM pharmacies WHERE id = %s"
            cursor.execute(query, (pharmacy_id,))
            pharmacy = cursor.fetchone()
            
            if not pharmacy:
                raise HTTPException(status_code=404, detail="Pharmacy not found")
            
            return pharmacy
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/all")
async def get_all_pharmacies():
    """Get all pharmacies"""
    try:
        with db.get_cursor() as cursor:
            query = "SELECT * FROM pharmacies WHERE user_id IS NOT NULL"
            cursor.execute(query)
            pharmacies = cursor.fetchall()
            
            return pharmacies
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/dashboard")
async def get_pharmacy_dashboard(authorization: str = Header(default=None)):
    """Get pharmacy dashboard metrics for logged-in account"""
    user_id = get_user_from_authorization(authorization)
    try:
        with db.get_cursor() as cursor:
            pharmacy_id = get_my_pharmacy_id(cursor, user_id)

            cursor.execute(
                """
                SELECT COUNT(*) AS total_medicines,
                       COALESCE(SUM(CASE WHEN quantity <= 20 THEN 1 ELSE 0 END), 0) AS low_stock_items
                FROM medicine_inventory
                WHERE pharmacy_id = %s
                """,
                (pharmacy_id,),
            )
            medicines = cursor.fetchone()

            cursor.execute(
                "SELECT COALESCE(SUM(units_available), 0) AS total_blood_units FROM blood_bank WHERE pharmacy_id = %s",
                (pharmacy_id,),
            )
            blood = cursor.fetchone()

            cursor.execute(
                """
                SELECT COALESCE(SUM(total_price), 0) AS today_sales
                FROM medicine_orders
                WHERE pharmacy_id = %s AND DATE(order_date) = CURDATE()
                """,
                (pharmacy_id,),
            )
            sales = cursor.fetchone()

            cursor.execute(
                """
                SELECT COUNT(*) AS urgent_count
                FROM blood_requests
                WHERE urgency IN ('urgent', 'emergency') AND status = 'pending'
                """,
            )
            urgent = cursor.fetchone()

            return {
                "total_medicines": medicines["total_medicines"],
                "low_stock_items": medicines["low_stock_items"],
                "total_blood_units": blood["total_blood_units"],
                "today_sales": float(sales["today_sales"] or 0),
                "urgent_count": urgent["urgent_count"],
                "stock_chart_data": {
                    "in_stock": max(0, medicines["total_medicines"] - medicines["low_stock_items"]),
                    "low_stock": medicines["low_stock_items"],
                    "out_of_stock": 0,
                },
                "sales_chart_data": {
                    "labels": ["Today"],
                    "values": [float(sales["today_sales"] or 0)],
                },
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/my")
async def get_my_pharmacy(authorization: str = Header(default=None)):
    """Get pharmacy record linked to the logged-in email account"""
    user_id = get_user_from_authorization(authorization)
    try:
        with db.get_cursor() as cursor:
            cursor.execute("SELECT * FROM pharmacies WHERE user_id = %s LIMIT 1", (user_id,))
            pharmacy = cursor.fetchone()
            if not pharmacy:
                return {"message": "No pharmacy record yet", "user_id": user_id}
            return pharmacy
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/my")
async def upsert_my_pharmacy(pharmacy_data: dict, authorization: str = Header(default=None)):
    """Create or update pharmacy details for the logged-in email account"""
    user_id = get_user_from_authorization(authorization)
    try:
        with db.get_cursor() as cursor:
            cursor.execute("SELECT id FROM pharmacies WHERE user_id = %s LIMIT 1", (user_id,))
            pharmacy = cursor.fetchone()

            values = (
                pharmacy_data.get("pharmacy_name"),
                pharmacy_data.get("address"),
                pharmacy_data.get("phone"),
                pharmacy_data.get("email"),
                pharmacy_data.get("city"),
                pharmacy_data.get("state"),
                pharmacy_data.get("latitude"),
                pharmacy_data.get("longitude"),
                pharmacy_data.get("website"),
            )

            if pharmacy:
                cursor.execute(
                    """
                    UPDATE pharmacies
                    SET pharmacy_name = %s, address = %s, phone = %s, email = %s,
                        city = %s, state = %s, latitude = %s, longitude = %s,
                        website = %s
                    WHERE id = %s
                    """,
                    (*values, pharmacy["id"]),
                )
                pharmacy_id = pharmacy["id"]
            else:
                cursor.execute(
                    """
                    INSERT INTO pharmacies (
                        user_id, pharmacy_name, address, phone, email, city, state,
                        latitude, longitude, website
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (user_id, *values),
                )
                pharmacy_id = cursor.lastrowid

            return {
                "success": True,
                "pharmacy_id": pharmacy_id,
                "message": "Pharmacy details saved to this email account"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== MEDICINE INVENTORY ====================

@router.post("/medicines", response_model=dict)
async def add_medicine(medicine_data: MedicineInventoryCreate):
    """Add medicine to inventory"""
    try:
        with db.get_cursor() as cursor:
            query = """
                INSERT INTO medicine_inventory (
                    pharmacy_id, medicine_name, generic_name, dosage, quantity,
                    price, manufacturer, expiry_date
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                medicine_data.pharmacy_id, medicine_data.medicine_name,
                medicine_data.generic_name, medicine_data.dosage, medicine_data.quantity,
                medicine_data.price, medicine_data.manufacturer, medicine_data.expiry_date
            ))
            
            medicine_id = cursor.lastrowid
            
            return {
                "success": True,
                "medicine_id": medicine_id,
                "message": "Medicine added to inventory"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/medicines")
async def get_my_medicines(authorization: str = Header(default=None)):
    """Get medicines for logged-in pharmacy"""
    user_id = get_user_from_authorization(authorization)
    try:
        with db.get_cursor() as cursor:
            pharmacy_id = get_my_pharmacy_id(cursor, user_id)
            query = """
                SELECT * FROM medicine_inventory
                WHERE pharmacy_id = %s
                ORDER BY medicine_name
            """
            cursor.execute(query, (pharmacy_id,))
            return cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/medicines/{pharmacy_id}")
async def get_pharmacy_medicines(pharmacy_id: int):
    """Get pharmacy medicines"""
    try:
        with db.get_cursor() as cursor:
            query = """
                SELECT * FROM medicine_inventory
                WHERE pharmacy_id = %s AND quantity > 0
                ORDER BY medicine_name
            """
            cursor.execute(query, (pharmacy_id,))
            medicines = cursor.fetchall()
            
            return medicines
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/medicines/search/{medicine_name}")
async def search_medicine(medicine_name: str):
    """Search for medicine across all pharmacies"""
    try:
        with db.get_cursor() as cursor:
            query = """
                SELECT p.id, p.pharmacy_name, p.phone, p.address, p.latitude, p.longitude,
                       m.medicine_name, m.dosage, m.quantity, m.price
                FROM medicine_inventory m
                JOIN pharmacies p ON m.pharmacy_id = p.id
                WHERE m.medicine_name LIKE %s AND m.quantity > 0
                ORDER BY m.price ASC
            """
            cursor.execute(query, (f"%{medicine_name}%",))
            results = cursor.fetchall()
            
            return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/medicines/{medicine_id}/quantity")
async def update_medicine_quantity(medicine_id: int, quantity: int):
    """Update medicine quantity"""
    try:
        with db.get_cursor() as cursor:
            query = """
                UPDATE medicine_inventory
                SET quantity = %s, updated_at = NOW()
                WHERE id = %s
            """
            cursor.execute(query, (quantity, medicine_id))
            
            return {"success": True, "message": "Medicine quantity updated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== BLOOD BANK ====================

@router.post("/blood", response_model=dict)
async def add_blood_inventory(blood_data: BloodBankCreate):
    """Add blood to inventory"""
    try:
        with db.get_cursor() as cursor:
            # Check if blood type exists
            check_query = """
                SELECT id FROM blood_bank
                WHERE pharmacy_id = %s AND blood_type = %s
            """
            cursor.execute(check_query, (blood_data.pharmacy_id, blood_data.blood_type))
            
            if cursor.fetchone():
                # Update existing
                update_query = """
                    UPDATE blood_bank
                    SET units_available = units_available + %s, updated_at = NOW()
                    WHERE pharmacy_id = %s AND blood_type = %s
                """
                cursor.execute(update_query, (
                    blood_data.units_available, blood_data.pharmacy_id, blood_data.blood_type
                ))
                return {"success": True, "message": "Blood inventory updated"}
            else:
                # Insert new
                query = """
                    INSERT INTO blood_bank (
                        pharmacy_id, blood_type, units_available, collection_date,
                        expiry_date, donor_name, donor_phone
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(query, (
                    blood_data.pharmacy_id, blood_data.blood_type, blood_data.units_available,
                    blood_data.collection_date, blood_data.expiry_date,
                    blood_data.donor_name, blood_data.donor_phone
                ))
                
                return {"success": True, "message": "Blood inventory added"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/blood/{pharmacy_id}")
async def get_blood_inventory(pharmacy_id: int):
    """Get blood inventory"""
    try:
        with db.get_cursor() as cursor:
            query = """
                SELECT * FROM blood_bank
                WHERE pharmacy_id = %s AND units_available > 0
                ORDER BY blood_type
            """
            cursor.execute(query, (pharmacy_id,))
            blood = cursor.fetchall()
            
            return blood
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/blood-inventory")
async def get_my_blood_inventory(authorization: str = Header(default=None)):
    """Get blood inventory for logged-in pharmacy as a type-to-units map"""
    user_id = get_user_from_authorization(authorization)
    try:
        with db.get_cursor() as cursor:
            pharmacy_id = get_my_pharmacy_id(cursor, user_id)
            cursor.execute("SELECT blood_type, units_available FROM blood_bank WHERE pharmacy_id = %s", (pharmacy_id,))
            rows = cursor.fetchall()
            inventory = {blood_type: 0 for blood_type in ["O+", "O-", "A+", "A-", "B+", "B-", "AB+", "AB-"]}
            for row in rows:
                inventory[row["blood_type"]] = row["units_available"]
            return inventory
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/blood-inventory/{blood_type}")
async def update_my_blood_inventory(blood_type: str, payload: dict, authorization: str = Header(default=None)):
    """Set blood units for logged-in pharmacy"""
    user_id = get_user_from_authorization(authorization)
    try:
        units = int(payload.get("units", 0))
        with db.get_cursor() as cursor:
            pharmacy_id = get_my_pharmacy_id(cursor, user_id)
            cursor.execute(
                "SELECT id FROM blood_bank WHERE pharmacy_id = %s AND blood_type = %s",
                (pharmacy_id, blood_type),
            )
            existing = cursor.fetchone()
            if existing:
                cursor.execute(
                    "UPDATE blood_bank SET units_available = %s, updated_at = NOW() WHERE id = %s",
                    (units, existing["id"]),
                )
            else:
                cursor.execute(
                    """
                    INSERT INTO blood_bank (pharmacy_id, blood_type, units_available, collection_date, expiry_date)
                    VALUES (%s, %s, %s, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 35 DAY))
                    """,
                    (pharmacy_id, blood_type, units),
                )
            return {"success": True, "message": "Blood stock updated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/blood/search/{blood_type}")
async def search_blood(blood_type: str):
    """Search for blood type across all pharmacies"""
    try:
        with db.get_cursor() as cursor:
            query = """
                SELECT p.id, p.pharmacy_name, p.phone, p.address,
                       b.blood_type, b.units_available, b.expiry_date
                FROM blood_bank b
                JOIN pharmacies p ON b.pharmacy_id = p.id
                WHERE b.blood_type = %s AND b.units_available > 0
            """
            cursor.execute(query, (blood_type,))
            results = cursor.fetchall()
            
            return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== BLOOD REQUESTS ====================

@router.post("/blood-request", response_model=dict)
async def create_blood_request(request_data: BloodRequestCreate):
    """Create blood request"""
    try:
        with db.get_cursor() as cursor:
            query = """
                INSERT INTO blood_requests (
                    patient_id, blood_type, units_needed, urgency, status
                ) VALUES (%s, %s, %s, %s, 'pending')
            """
            cursor.execute(query, (
                request_data.patient_id, request_data.blood_type,
                request_data.units_needed, request_data.urgency
            ))
            
            request_id = cursor.lastrowid
            
            return {
                "success": True,
                "request_id": request_id,
                "message": "Blood request created"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/blood-requests/{patient_id}")
async def get_blood_requests(patient_id: int):
    """Get patient blood requests"""
    try:
        with db.get_cursor() as cursor:
            query = """
                SELECT * FROM blood_requests
                WHERE patient_id = %s
                ORDER BY request_date DESC
            """
            cursor.execute(query, (patient_id,))
            requests = cursor.fetchall()
            
            return requests
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/orders")
async def get_my_orders(authorization: str = Header(default=None)):
    """Get medicine orders for logged-in pharmacy"""
    user_id = get_user_from_authorization(authorization)
    try:
        with db.get_cursor() as cursor:
            pharmacy_id = get_my_pharmacy_id(cursor, user_id)
            query = """
                SELECT o.id, CONCAT(p.first_name, ' ', p.last_name) AS customer_name,
                       COUNT(oi.id) AS items_count, o.total_price AS amount,
                       o.order_date AS created_at, o.status
                FROM medicine_orders o
                JOIN patients p ON o.patient_id = p.id
                LEFT JOIN medicine_order_items oi ON oi.order_id = o.id
                WHERE o.pharmacy_id = %s
                GROUP BY o.id, p.first_name, p.last_name, o.total_price, o.order_date, o.status
                ORDER BY o.order_date DESC
            """
            cursor.execute(query, (pharmacy_id,))
            return cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/requests")
async def get_my_requests(authorization: str = Header(default=None)):
    """Get pending requests for pharmacy dashboard"""
    get_user_from_authorization(authorization)
    try:
        with db.get_cursor() as cursor:
            cursor.execute(
                """
                SELECT br.*, CONCAT(p.first_name, ' ', p.last_name) AS patient_name
                FROM blood_requests br
                JOIN patients p ON br.patient_id = p.id
                WHERE br.status = 'pending'
                ORDER BY br.request_date DESC
                """
            )
            blood = cursor.fetchall()
            return {
                "emergency": [],
                "medicine": [],
                "blood": blood,
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/urgent-requests")
async def get_urgent_requests(authorization: str = Header(default=None)):
    """Get urgent pharmacy requests"""
    get_user_from_authorization(authorization)
    try:
        with db.get_cursor() as cursor:
            cursor.execute(
                """
                SELECT id, 'Blood' AS type,
                       CONCAT(blood_type, ' - ', units_needed, ' units') AS description,
                       request_date AS created_at
                FROM blood_requests
                WHERE urgency IN ('urgent', 'emergency') AND status = 'pending'
                ORDER BY request_date DESC
                LIMIT 10
                """
            )
            return cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sales")
async def get_sales_summary(authorization: str = Header(default=None)):
    """Get sales summary for logged-in pharmacy"""
    user_id = get_user_from_authorization(authorization)
    try:
        with db.get_cursor() as cursor:
            pharmacy_id = get_my_pharmacy_id(cursor, user_id)
            cursor.execute(
                """
                SELECT
                    COALESCE(SUM(CASE WHEN DATE(order_date) = CURDATE() THEN total_price ELSE 0 END), 0) AS today_total,
                    COALESCE(SUM(CASE WHEN order_date >= DATE_SUB(NOW(), INTERVAL 7 DAY) THEN total_price ELSE 0 END), 0) AS week_total,
                    COALESCE(SUM(CASE WHEN order_date >= DATE_SUB(NOW(), INTERVAL 30 DAY) THEN total_price ELSE 0 END), 0) AS month_total,
                    COUNT(*) AS total_orders
                FROM medicine_orders
                WHERE pharmacy_id = %s
                """,
                (pharmacy_id,),
            )
            totals = cursor.fetchone()

            cursor.execute(
                """
                SELECT mi.medicine_name AS name,
                       COALESCE(SUM(oi.quantity), 0) AS units_sold,
                       COALESCE(SUM(oi.price * oi.quantity), 0) AS revenue
                FROM medicine_order_items oi
                JOIN medicine_inventory mi ON oi.medicine_id = mi.id
                JOIN medicine_orders o ON oi.order_id = o.id
                WHERE o.pharmacy_id = %s
                GROUP BY mi.medicine_name
                ORDER BY revenue DESC
                LIMIT 5
                """,
                (pharmacy_id,),
            )
            top_medicines = cursor.fetchall()

            return {
                "today_total": float(totals["today_total"] or 0),
                "week_total": float(totals["week_total"] or 0),
                "month_total": float(totals["month_total"] or 0),
                "total_orders": totals["total_orders"],
                "top_medicines": top_medicines,
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/blood-requests/{request_id}/fulfill")
async def fulfill_blood_request(request_id: int, pharmacy_id: int):
    """Fulfill blood request"""
    try:
        with db.get_cursor() as cursor:
            query = """
                UPDATE blood_requests
                SET status = 'fulfilled', fulfilled_date = CURDATE(), fulfilled_by = %s
                WHERE id = %s
            """
            cursor.execute(query, (pharmacy_id, request_id))
            
            # Update blood inventory
            blood_query = """
                SELECT patient_id, blood_type, units_needed FROM blood_requests WHERE id = %s
            """
            cursor.execute(blood_query, (request_id,))
            request = cursor.fetchone()
            
            inventory_query = """
                UPDATE blood_bank
                SET units_available = units_available - %s
                WHERE pharmacy_id = %s AND blood_type = %s
            """
            cursor.execute(inventory_query, (
                request['units_needed'], pharmacy_id, request['blood_type']
            ))
            
            return {"success": True, "message": "Blood request fulfilled"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
