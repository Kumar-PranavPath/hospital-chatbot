
import sqlite3
from datetime import date, timedelta


DOCTOR_SLOTS = {
    "Cardiology": ["10:00 AM", "11:00 AM", "12:00 PM", "2:00 PM", "3:00 PM"],
    "Neurology": ["10:00 AM", "12:00 PM", "3:00 PM"],
    "Orthopedics": ["11:00 AM", "2:00 PM"],
    "General Medicine": ["9:00 AM", "10:00 AM", "3:00 PM"],
}


def generate_future_slots():
    conn = sqlite3.connect("hospital.db")
    cursor = conn.cursor()

    today = date.today()

    # Generate slots for the next 7 days.
    for day in range(1, 8):
        appointment_date = (
            today + timedelta(days=day)
        ).strftime("%Y-%m-%d")

        for department, times in DOCTOR_SLOTS.items():

            cursor.execute(
                "SELECT id FROM doctors WHERE department = ?",
                (department,)
            )

            doctor = cursor.fetchone()

            if doctor is None:
                continue

            doctor_id = doctor[0]

            for appointment_time in times:
                cursor.execute("""
                    INSERT INTO appointment_slots
                    (doctor_id, date, time, available)
                    SELECT ?, ?, ?, 1
                    WHERE NOT EXISTS (
                        SELECT 1 FROM appointment_slots
                        WHERE doctor_id = ?
                        AND date = ?
                        AND time = ?
                    )
                """, (
                    doctor_id,
                    appointment_date,
                    appointment_time,
                    doctor_id,
                    appointment_date,
                    appointment_time
                ))

    conn.commit()
    conn.close()
