
import pandas as pd

INPUT_FILE = "data/intents.csv"
OUTPUT_FILE = "data/intents_augmented.csv"

# Intent-specific natural language variations
templates = {
    "book_appointment": [
        "I would like to schedule a doctor visit",
        "Can I make an appointment with a doctor",
        "I need to see a doctor",
        "Help me book a consultation",
        "I want to schedule a medical consultation",
    ],

    "cancel_appointment": [
        "I want to withdraw my booking",
        "Please cancel my doctor appointment",
        "I no longer need my appointment",
        "Help me cancel my booking",
        "I need to remove my appointment",
    ],

    "doctor_availability": [
        "Which doctors are available",
        "Can I see the list of available doctors",
        "Tell me which doctors I can consult",
        "Is a doctor available for consultation",
    ],

    "consultation_fee": [
        "What is the price of a doctor consultation",
        "How much do I need to pay for a checkup",
        "Tell me the doctor's consultation charges",
        "What are the medical consultation costs",
    ],

    "available_departments": [
        "Which medical departments do you have",
        "Show me the list of hospital departments",
        "What specialties are available here",
        "Which departments can I visit",
    ],

    "hospital_timings": [
        "When does the hospital open",
        "What time does the hospital close",
        "Tell me the hospital working hours",
        "When can I visit the hospital",
    ],

    "visiting_hours": [
        "When can visitors meet patients",
        "What time are patients allowed visitors",
        "Tell me the patient visiting schedule",
        "When are visiting hours",
    ],

    "department_location": [
        "Where can I find this department",
        "Tell me the location of the department",
        "Which floor is the department on",
        "Where is the department situated",
    ],

    "greeting": [
        "Hello there",
        "Good morning",
        "Good evening",
        "Hey there",
        "Greetings",
    ],

    "emergency_services": [
        "Can I get emergency medical help",
        "Does the hospital handle emergencies",
        "Is emergency care available",
        "Where should I go for emergency treatment",
    ],

    "view_appointment": [
        "Show my booked appointments",
        "When is my next appointment",
        "Can you check my existing booking",
        "I want to see my appointment details",
        "Do I have any appointments booked",
        "Display my appointment information",
    ],
}

# Load original data
data = pd.read_csv(INPUT_FILE)

# Keep all original examples
generated_rows = []

# Add intent-specific examples
for intent, sentences in templates.items():
    for sentence in sentences:
        generated_rows.append({
            "text": sentence,
            "intent": intent
        })

# Remove duplicate sentences
result = pd.DataFrame(generated_rows)
result["text"] = result["text"].str.strip()
result = result.drop_duplicates(subset=["text"])

# Save output separately
result.to_csv(OUTPUT_FILE, index=False)

print("Original examples:", len(data))
print("Augmented examples:", len(result))
print("\nExamples per intent:")
print(result["intent"].value_counts().to_string())
print("\nSaved to:", OUTPUT_FILE)
