
import sqlite3
from datetime import datetime, timedelta

connection = sqlite3.connect("hospital.db")
cursor = connection.cursor()

today = datetime.now().date()

appointment_dates = [
    (today + timedelta(days=day)).strftime("%Y-%m-%d")
    for day in range(1, 8)
]

# Prevent duplicate doctor records.
cursor.execute("""
    CREATE UNIQUE INDEX IF NOT EXISTS idx_doctors_unique
    ON doctors (name, department)
""")

# Preserve existing doctors.
doctors = [
    ("Dr. Sharma", "Cardiology", 500),
    ("Dr. Mehta", "Neurology", 600),
    ("Dr. Verma", "Orthopedics", 400),
    ("Dr. Singh", "General Medicine", 300),
]

for name, department, fee in doctors:
    cursor.execute(
        """
        INSERT OR IGNORE INTO doctors
        (name, department, consultation_fee)
        VALUES (?, ?, ?)
        """,
        (name, department, fee)
    )

# Remove only old slots that are not linked to appointments.
cursor.execute("""
    DELETE FROM appointment_slots
    WHERE date < ?
    AND id NOT IN (
        SELECT id FROM appointment_slots
        WHERE id IN (
            SELECT s.id
            FROM appointment_slots s
            JOIN appointments a
            ON a.date = s.date
            AND a.time = s.time
            AND a.doctor_id = s.doctor_id
        )
    )
""", (today.strftime("%Y-%m-%d"),))

# Get actual doctor IDs instead of assuming IDs 1, 2, 3, 4.
doctor_slots = {
    "Cardiology": ["10:00 AM", "11:00 AM", "12:00 PM", "2:00 PM", "3:00 PM"],
    "Neurology": ["10:00 AM", "12:00 PM", "3:00 PM"],
    "Orthopedics": ["11:00 AM", "2:00 PM"],
    "General Medicine": ["9:00 AM", "10:00 AM", "3:00 PM"],
}

# Create slots without duplicating existing records.
for department, times in doctor_slots.items():
    cursor.execute(
        "SELECT id FROM doctors WHERE department = ?",
        (department,)
    )
    doctor = cursor.fetchone()

    if doctor is None:
        continue

    doctor_id = doctor[0]

    for appointment_date in appointment_dates:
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

connection.commit()

cursor.execute("SELECT COUNT(*) FROM doctors")
print("Doctors:", cursor.fetchone()[0])

cursor.execute("SELECT COUNT(*) FROM appointment_slots")
print("Total slots:", cursor.fetchone()[0])

print("Dates covered:", appointment_dates[0], "to", appointment_dates[-1])

connection.close()

print("Database updated successfully!")
