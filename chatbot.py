import joblib
import sqlite3
import re
from datetime import datetime, timedelta
from rapidfuzz import process, fuzz
from faq import get_faq_answer
from dialogue_manager import AppointmentState, CancellationState
from slot_manager import generate_future_slots
# =========================================================
# LOAD INTENT MODEL
# =========================================================
intent_model = joblib.load("models/intent_model.pkl")
# Conversation state is initialized separately for each user session.
# =========================================================
# INTENT PREDICTION
# =========================================================
def predict_intent(user_message):
    return intent_model.predict([user_message])[0]
def is_greeting(message):
    message = message.lower().strip()
    greetings = [
        "hi",
        "hello",
        "hey",
        "hi there",
        "hello there",
        "good morning",
        "good afternoon",
        "good evening"
    ]
    return message in greetings
# =========================================================
# NORMALIZE DEPARTMENT
# =========================================================
def normalize_department(message):
    message = message.lower().strip()
    departments = [
        "Cardiology",
        "Neurology",
        "Orthopedics",
        "General Medicine"
    ]
    # First check for common department keywords
    department_keywords = {
        "cardio": "Cardiology",
        "cardiology": "Cardiology",
        "heart": "Cardiology",
        "neuro": "Neurology",
        "neurology": "Neurology",
        "ortho": "Orthopedics",
        "orthopedic": "Orthopedics",
        "orthopedics": "Orthopedics",
        "general": "General Medicine",
        "general medicine": "General Medicine"
    }
    if message in department_keywords:
        return department_keywords[message]
    # Fuzzy matching for small spelling mistakes
    result = process.extractOne(
        message,
        departments,
        scorer=fuzz.WRatio
    )
    if result is None:
        return message.title()
    best_match, score, _ = result
    print(
        f"[DEBUG] Department match: "
        f"{message} -> {best_match} ({score:.1f})"
    )
    # Use a much higher threshold for fuzzy matching
    if score >= 70:
        return best_match
    return None
# =========================================================
# CHECK IF USER IS ASKING ABOUT DEPARTMENTS
# =========================================================
def is_department_question(message):
    message = message.lower().strip()
    department_questions = [
        "what departments do you have",
        "what departments are available",
        "which departments do you have",
        "which departments are available",
        "what medical departments do you have",
        "what departments does the hospital have"
    ]
    return message in department_questions
# =========================================================
# NORMALIZE DATE
# =========================================================
def normalize_date(date):
    date = date.lower().strip()
    today = datetime.now().date()
    if date == "today":
        return today.strftime("%Y-%m-%d")
    if date == "tomorrow":
        tomorrow = today + timedelta(days=1)
        return tomorrow.strftime("%Y-%m-%d")
    if date == "day after tomorrow":
        day_after = today + timedelta(days=2)
        return day_after.strftime("%Y-%m-%d")
    # "2 days after tomorrow" = 3 days from today
    match = re.match(
        r"^(\d+)\s+days?\s+after\s+tomorrow$",
        date
    )
    if match:
        days = int(match.group(1))
        target_date = today + timedelta(days=days + 1)
        return target_date.strftime("%Y-%m-%d")
    # "2 days from now"
    match = re.match(
        r"^(\d+)\s+days?\s+from\s+now$",
        date
    )
    if match:
        days = int(match.group(1))
        target_date = today + timedelta(days=days)
        return target_date.strftime("%Y-%m-%d")
    # YYYY-MM-DD
    if re.match(r"^\d{4}-\d{2}-\d{2}$", date):
        return date
    return date
# =========================================================
# NORMALIZE TIME
# =========================================================
def normalize_time(time):
    time = time.lower().strip()
    # Remove spaces
    cleaned_time = time.replace(" ", "")
    # Examples:
    # 5pm
    # 5:30pm
    # 10am
    # 10:30am
    pattern = r"^(\d{1,2})(?::(\d{2}))?(am|pm)$"
    match = re.match(pattern, cleaned_time)
    if match:
        hour = int(match.group(1))
        minute = match.group(2)
        if minute is None:
            minute = "00"
        period = match.group(3).upper()
        # Validate hour
        if hour < 1 or hour > 12:
            return None
        return f"{hour}:{minute} {period}"
    return None
def extract_time_from_message(message):
    message = message.lower().strip()
    pattern = r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm)\b"
    match = re.search(pattern, message)
    if match:
        hour = int(match.group(1))
        minute = match.group(2)
        if minute is None:
            minute = "00"
        period = match.group(3).upper()
        if hour < 1 or hour > 12:
            return None
        return f"{hour}:{minute} {period}"
    return None
# =========================================================
# GET AVAILABLE DOCTORS
# =========================================================
def get_available_doctors():
    connection = sqlite3.connect("hospital.db")
    cursor = connection.cursor()
    query = """
    SELECT name, department, consultation_fee
    FROM doctors
    ORDER BY id
    """
    cursor.execute(query)
    results = cursor.fetchall()
    connection.close()
    return results
# =========================================================
# GET AVAILABLE TIMES
# =========================================================
def get_available_times(department, date):
    connection = sqlite3.connect("hospital.db")
    cursor = connection.cursor()
    query = """
    SELECT appointment_slots.time
    FROM appointment_slots
    JOIN doctors
        ON doctors.id = appointment_slots.doctor_id
    WHERE doctors.department = ?
      AND appointment_slots.date = ?
      AND appointment_slots.available = 1
    ORDER BY appointment_slots.id
    """
    cursor.execute(query, (department, date))
    results = cursor.fetchall()
    connection.close()
    return [row[0] for row in results]
# =========================================================
# CHECK IF USER IS ASKING ABOUT AVAILABLE SLOTS
# =========================================================
def is_slots_question(message):
    message = message.lower().strip()
    slot_questions = [
        "what slots are available",
        "which slots are available",
        "what time slots are available",
        "which time slots are available",
        "what times are available",
        "which times are available",
        "show available slots",
        "show me available slots",
        "available slots",
        "available times"
    ]
    # Exact match first
    if message in slot_questions:
        return True
    # Allow small spelling mistakes such as:
    # "what timde is available"
    # "what slot is available"
    result = process.extractOne(
        message,
        slot_questions,
        scorer=fuzz.ratio
    )
    if result is not None:
        _, score, _ = result
        if score >= 75:
            return True
    return False
# =========================================================
# BOOK APPOINTMENT
# =========================================================
def get_appointment_details(department, date, time):
    connection = sqlite3.connect("hospital.db")
    cursor = connection.cursor()
    query = """
    SELECT doctors.name, doctors.consultation_fee
    FROM doctors
    JOIN appointment_slots
        ON doctors.id = appointment_slots.doctor_id
    WHERE doctors.department = ?
      AND appointment_slots.date = ?
      AND appointment_slots.time = ?
      AND appointment_slots.available = 1
    LIMIT 1
    """
    cursor.execute(query, (department, date, time))
    result = cursor.fetchone()
    connection.close()
    if result is None:
        return None
    return {
        "doctor_name": result[0],
        "consultation_fee": result[1]
    }
def book_appointment(patient_name, department, date, time):
    connection = sqlite3.connect("hospital.db")
    cursor = connection.cursor()
    query = """
    SELECT
        doctors.id,
        doctors.name,
        doctors.consultation_fee,
        appointment_slots.id
    FROM doctors
    JOIN appointment_slots
        ON doctors.id = appointment_slots.doctor_id
    WHERE doctors.department = ?
      AND appointment_slots.date = ?
      AND appointment_slots.time = ?
      AND appointment_slots.available = 1
    LIMIT 1
    """
    cursor.execute(query, (department, date, time))
    result = cursor.fetchone()
    if result is None:
        connection.close()
        return None
    doctor_id = result[0]
    doctor_name = result[1]
    consultation_fee = result[2]
    slot_id = result[3]
    # Save appointment
    cursor.execute("""
    INSERT INTO appointments
    (patient_name, doctor_id, date, time, status)
    VALUES (?, ?, ?, ?, ?)
    """, (
        patient_name,
        doctor_id,
        date,
        time,
        "booked"
    ))
    # Mark slot unavailable
    cursor.execute("""
    UPDATE appointment_slots
    SET available = 0
    WHERE id = ?
    """, (slot_id,))
    connection.commit()
    connection.close()
    return {
        "doctor_name": doctor_name,
        "consultation_fee": consultation_fee
    }
def cancel_appointment(patient_name, date, time):
    connection = sqlite3.connect("hospital.db")
    cursor = connection.cursor()
    query = """
    SELECT id, doctor_id
    FROM appointments
    WHERE patient_name = ?
    AND date = ?
    AND time = ?
    AND status = 'booked'
    LIMIT 1
    """
    cursor.execute(query, (patient_name, date, time))
    appointment = cursor.fetchone()
    if appointment is None:
        connection.close()
        return False
    appointment_id = appointment[0]
    doctor_id = appointment[1]
    # Mark appointment as cancelled
    cursor.execute(
        """
        UPDATE appointments
        SET status = 'cancelled'
        WHERE id = ?
        """,
        (appointment_id,)
    )
    # Make the slot available again
    cursor.execute(
        """
        UPDATE appointment_slots
        SET available = 1
        WHERE doctor_id = ?
        AND date = ?
        AND time = ?
        """,
        (doctor_id, date, time)
    )
    connection.commit()
    connection.close()
    return True

# =========================================================
# CHATBOT RESPONSE
# =========================================================
def chatbot_response(user_message, session):
    """Process one message using state isolated to the supplied user session."""
    if "appointment_state" not in session:
        session["appointment_state"] = AppointmentState()
    if "cancellation_state" not in session:
        session["cancellation_state"] = CancellationState()
    if "booking_started" not in session:
        session["booking_started"] = False
    if "cancellation_started" not in session:
        session["cancellation_started"] = False
    if "waiting_for_confirmation" not in session:
        session["waiting_for_confirmation"] = False

    appointment_state = session["appointment_state"]
    cancellation_state = session["cancellation_state"]
    booking_started = session["booking_started"]
    cancellation_started = session["cancellation_started"]
    waiting_for_confirmation = session["waiting_for_confirmation"]
    generate_future_slots()
    try:
        user_message = user_message.strip()
        # Check whether the user is asking an FAQ question
        faq_answer, faq_score = get_faq_answer(user_message)

        message_lower = user_message.lower()

        faq_keywords = [
            "opd", "hours", "timing", "timings",
            "visiting", "visit", "fee", "fees",
            "cost", "emergency", "location",
            "where", "open", "closed"
        ]

        if faq_score >= 0.45 and any(
            keyword in message_lower for keyword in faq_keywords
        ):
            return faq_answer
        # Handle appointment confirmation
        if waiting_for_confirmation:
            if user_message.lower() in ["yes", "y", "confirm"]:
                waiting_for_confirmation = False
                # Continue with the booking
                patient_name = appointment_state.patient_name
                department = appointment_state.department
                date = appointment_state.date
                time = appointment_state.time
                booking_result = book_appointment(
                    patient_name,
                    department,
                    date,
                    time
                )
                booking_started = False
                if booking_result:
                    return (
                         "Appointment booked successfully!\n\n"
                         f"Patient Name: {patient_name}\n"
                         f"Doctor: {booking_result['doctor_name']}\n"
                        f"Department: {department}\n"
                        f"Date: {date}\n"
                        f"Time: {time}\n"
                        f"Consultation Fee: ₹{booking_result['consultation_fee']}"
                    )
                return "Sorry, the appointment could not be booked."
            if user_message.lower() in ["no", "n"]:
                waiting_for_confirmation = False
                appointment_state = AppointmentState()
                booking_started = False
                return "Okay, the appointment was not booked."
            return "Please reply with yes or no."
        # Handle an active cancellation conversation
        if cancellation_started:
            if cancellation_state.patient_name is None:
                cancellation_state.patient_name = user_message.strip()
                return "What was the appointment date? (e.g. tomorrow or 2026-10-15)"
            if cancellation_state.date is None:
                cancellation_state.date = normalize_date(user_message)
                if cancellation_state.date is None:
                    return "I couldn't understand that date. Please try again."
                return "What was the appointment time? (e.g. 10 am or 2 pm)"
            if cancellation_state.time is None:
                cancellation_state.time = normalize_time(user_message)
                if cancellation_state.time is None:
                    return "I couldn't understand that time. Please try again."
                cancelled = cancel_appointment(
                    cancellation_state.patient_name,
                    cancellation_state.date,
                    cancellation_state.time
                )
                cancellation_state = CancellationState()
                cancellation_started = False
                if cancelled:
                    return "Your appointment has been cancelled successfully."
                return (
                    "I couldn't find a booked appointment matching those details. "
                    "Please check the name, date, and time."
                )
        # Handle greetings during an active appointment
        if booking_started and is_greeting(user_message):
            next_question = appointment_state.get_next_question()
            if next_question == "All appointment details have been provided.":
                return "Hello! Your appointment details are complete."
            return (
                "Hello! Let's continue with your appointment.\n"
                + next_question
            )
        # =====================================================
        # BOOKING MODE
        # =====================================================
        if booking_started:
                        # Allow cancellation intent during booking
            if predict_intent(user_message) == "cancel_appointment":
                appointment_state = AppointmentState()
                booking_started = False
                cancellation_state = CancellationState()
                cancellation_started = True
                return (
                    "Sure! I can help you cancel an appointment. "
                    "What name was it booked under?"
                )
            # Allow user to cancel the booking process
            if user_message.lower().strip() in [
                "cancel",
                "cancel booking",
                "stop",
                "never mind"
            ]:
                appointment_state = AppointmentState()
                booking_started = False
                return "Okay, I've cancelled the appointment booking."
            # -------------------------------------------------
            # PATIENT NAME
            # -------------------------------------------------
            if appointment_state.patient_name is None:
                appointment_state.patient_name = user_message
                return "Which department would you like?"
            # -------------------------------------------------
            # DEPARTMENT
            # -------------------------------------------------
            if appointment_state.department is None:
                # User asks about departments
                if is_department_question(user_message):
                    return (
                        "We have the following departments:\n\n"
                        "1. Cardiology\n"
                        "2. Neurology\n"
                        "3. Orthopedics\n"
                        "4. General Medicine\n\n"
                        "Which department would you like?"
                    )
                appointment_state.department = normalize_department(
                    user_message
                )
                if appointment_state.department is None:
                    return "I didn't understand that department. Please choose Cardiology, Neurology, Orthopedics, or General Medicine."
                return "What date would you prefer?"
            # -------------------------------------------------
            # DATE
            # -------------------------------------------------
        
        
            # DATE
            if appointment_state.date is None:

                normalized_date = normalize_date(user_message)

                try:
                    datetime.strptime(normalized_date, "%Y-%m-%d")
                except (ValueError, TypeError):
                    return (
                        "I couldn't understand that date. "
                        "Please enter today, tomorrow, "
                        "or a date like 2026-10-15."
                    )

                appointment_state.date = normalized_date

                return "What time would you prefer?"


            # -------------------------------------------------
            # TIME
            # -------------------------------------------------
            if appointment_state.time is None:
                # Handle greeting while booking
                if is_greeting(user_message):
                    return (
                        "Hello! Let's continue with your appointment.\n"
                        "What time would you prefer?"
                    )
                # User asks for available slots
                if is_slots_question(user_message):
                    available_times = get_available_times(
                        appointment_state.department,
                        appointment_state.date
                    )
                    if available_times:
                        available_text = "\n".join(
                            f"- {available_time}"
                            for available_time in available_times
                        )
                        return (
                            f"Available times for "
                            f"{appointment_state.department} "
                            f"on {appointment_state.date}:\n\n"
                            f"{available_text}\n\n"
                            "What time would you prefer?"
                        )
                    else:
                        return (
                            f"Sorry, there are no available slots for "
                            f"{appointment_state.department} "
                            f"on {appointment_state.date}.\n"
                            "Please choose another date."
                        )
                # First try to find a time inside the message
                normalized_time = extract_time_from_message(user_message)
                # If the message is only a time, normalize it normally
                if normalized_time is None:
                    normalized_time = normalize_time(user_message)
                # Invalid time
                if normalized_time is None:
                    return (
                        "I couldn't understand that time.\n"
                        "Please enter a time such as 10 am, "
                        "2 pm, or 5:30 pm."
                    )
                appointment_state.time = normalized_time
            # -------------------------------------------------
            # TRY TO BOOK
            # -------------------------------------------------
            patient_name = appointment_state.patient_name
            department = appointment_state.department
            date = appointment_state.date
            time = appointment_state.time
            booking_result = get_appointment_details(
                 department,
                date,
                time
            )
            # -------------------------------------------------
            # SLOT NOT AVAILABLE
            # -------------------------------------------------
            if booking_result is None:
                available_times = get_available_times(
                    department,
                    date
                )
                # Reset only the time
                appointment_state.time = None
                if available_times:
                    available_text = "\n".join(
                        f"- {available_time}"
                        for available_time in available_times
                    )
                    return (
                        f"Sorry, {time} is not available on {date}.\n\n"
                        "Available times are:\n"
                        f"{available_text}\n\n"
                        "What time would you prefer?"
                    )
                else:
                    # Keep the date so the user can provide another date
                    appointment_state.date = None
                    return (
                        f"Sorry, there are no available slots for "
                        f"{department} on {date}.\n\n"
                        "Please provide another date."
                    )
            # -------------------------------------------------
            # CONFIRM APPOINTMENT
            # -------------------------------------------------
            doctor_name = booking_result["doctor_name"]
            consultation_fee = booking_result["consultation_fee"]
            waiting_for_confirmation = True
            return (
                "Please confirm your appointment:\n\n"
                f"Patient Name: {patient_name}\n"
                f"Doctor: {doctor_name}\n"
                f"Department: {department}\n"
                f"Date: {date}\n"
                f"Time: {time}\n"
                f"Consultation Fee: ₹{consultation_fee}\n\n"
                "Would you like to confirm? (yes/no)"
            )
        # =====================================================
        # NORMAL INTENT MODE
        # =====================================================
        intent = predict_intent(user_message)
        # -----------------------------------------------------
        # GREETING
        # -----------------------------------------------------
        if intent == "greeting":
            return "Hello! How can I help you today?"
        # -----------------------------------------------------
        # BOOK APPOINTMENT
        # -----------------------------------------------------
        elif intent == "book_appointment":
            appointment_state.patient_name = None
            appointment_state.department = None
            appointment_state.date = None
            appointment_state.time = None
            booking_started = True
            return (
                "Sure! I can help you book an appointment. "
                "What is your name?"
            )
        # -----------------------------------------------------
        # DOCTOR AVAILABILITY
        # -----------------------------------------------------
        elif intent == "doctor_availability":
            message = user_message.lower()
            # Check if the user asked about a specific department
            department = None
            if "cardio" in message or "cardiologist" in message:
                department = "Cardiology"
            elif "neuro" in message or "neurologist" in message:
                department = "Neurology"
            elif "ortho" in message or "orthopedic" in message:
                department = "Orthopedics"
            elif "general medicine" in message:
                department = "General Medicine"
            doctors = get_available_doctors()
            # Filter doctors if a department was mentioned
            if department is not None:
                doctors = [
                    doctor
                    for doctor in doctors
                    if doctor[1].lower() == department.lower()
                ]
            if not doctors:
                return "Sorry, there are currently no doctors available."
            response = "Available doctors:\n\n"
            for doctor in doctors:
                name = doctor[0]
                doctor_department = doctor[1]
                fee = doctor[2]
                response += (
                    f"{name} - {doctor_department} - ₹{fee}\n"
                )
            return response
        # -----------------------------------------------------
        # CANCEL APPOINTMENT
        # -----------------------------------------------------
        elif intent == "cancel_appointment":
            cancellation_state = CancellationState()
            cancellation_started = True
            return "Sure! I can help you cancel an appointment. What name was it booked under?"
        # -----------------------------------------------------
        # FAQ
        # -----------------------------------------------------
        elif intent in [
            "hospital_timings",
            "visiting_hours",
            "department_location",
            "available_departments",
            "consultation_fee",
            "emergency_services"
        ]:
            answer, score = get_faq_answer(user_message)
            return answer
        # -----------------------------------------------------
        # UNKNOWN
        # -----------------------------------------------------
        else:
            return (
                "Sorry, I don't understand. "
                "Could you please rephrase that?"
            )
    finally:
        session["appointment_state"] = appointment_state
        session["cancellation_state"] = cancellation_state
        session["booking_started"] = booking_started
        session["cancellation_started"] = cancellation_started
        session["waiting_for_confirmation"] = waiting_for_confirmation

# =========================================================
# RUN CHATBOT
# =========================================================
if __name__ == "__main__":
    print("Hospital Chatbot")
    print("Type 'exit' to stop.\n")
    cli_session = {}
    while True:
        user_message = input("You: ")
        if user_message.lower().strip() == "exit":
            print("Bot: Goodbye!")
            break
        response = chatbot_response(user_message, cli_session)
        print("Bot:", response)
