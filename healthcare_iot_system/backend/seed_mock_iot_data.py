from app.database import db


def main():
    with db.get_cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO users (username, email, password_hash, user_type, is_active)
            VALUES (%s, %s, %s, %s, TRUE)
            ON DUPLICATE KEY UPDATE id = LAST_INSERT_ID(id)
            """,
            (
                "mockpatient",
                "mockpatient@example.com",
                "mock-password-hash",
                "patient",
            ),
        )
        user_id = cursor.lastrowid

        cursor.execute("SELECT id FROM patients WHERE user_id = %s", (user_id,))
        patient = cursor.fetchone()

        if patient:
            patient_id = patient["id"]
        else:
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
                    "Mock",
                    "Patient",
                    25,
                    "M",
                    "9999999999",
                    "Demo Address",
                    "None",
                    "None",
                    "Family Member",
                    "8888888888",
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

    print(f"Mock IoT data added successfully for patient_id={patient_id}")


if __name__ == "__main__":
    main()
