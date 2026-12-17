import sqlite3

# Connect to the database
connection = sqlite3.connect("hospital.db")

# Create a cursor
cursor = connection.cursor()


# 1. Doctors table
cursor.execute("""
CREATE TABLE IF NOT EXISTS doctors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    department TEXT NOT NULL,
    consultation_fee INTEGER NOT NULL
)
""")


# 2. Appointment slots table
cursor.execute("""
CREATE TABLE IF NOT EXISTS appointment_slots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    doctor_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    time TEXT NOT NULL,
    available INTEGER DEFAULT 1,
    FOREIGN KEY (doctor_id) REFERENCES doctors(id)
)
""")


# 3. Appointments table
cursor.execute("""
CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_name TEXT NOT NULL,
    doctor_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    time TEXT NOT NULL,
    status TEXT DEFAULT 'booked',
    FOREIGN KEY (doctor_id) REFERENCES doctors(id)
)
""")


# Save changes
connection.commit()

# Close connection
connection.close()

print("Database created successfully!")