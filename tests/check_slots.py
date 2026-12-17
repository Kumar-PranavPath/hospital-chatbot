
import sqlite3

conn = sqlite3.connect("hospital.db")
cursor = conn.cursor()

cursor.execute("""
    SELECT date, time, available
    FROM appointment_slots
    WHERE doctor_id IN (
        SELECT id FROM doctors
        WHERE department = 'Cardiology'
    )
    ORDER BY date, time
""")

slots = cursor.fetchall()

print("\nCARDIOLOGY AVAILABLE SLOTS:")
for slot in slots:
    print(slot)

if not slots:
    print("No Cardiology slots found in database.")

conn.close()
