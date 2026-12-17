import sqlite3

# Connect to the hospital database
connection = sqlite3.connect("hospital.db")
cursor = connection.cursor()

# Details we want to check
department = "Cardiology"
date = "2026-09-22"
time = "10:00 AM"

# Find an available doctor in that department
cursor.execute("""
SELECT doctors.id, doctors.name
FROM doctors
JOIN appointment_slots
ON doctors.id = appointment_slots.doctor_id
WHERE doctors.department = ?
AND appointment_slots.date = ?
AND appointment_slots.time = ?
AND appointment_slots.available = 1
""", (department, date, time))

doctor = cursor.fetchone()

if doctor:
    print("Appointment available!")
    print("Doctor:", doctor[1])
else:
    print("No appointment available.")

# Close database
connection.close()