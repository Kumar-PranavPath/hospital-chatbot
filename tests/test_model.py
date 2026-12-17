import joblib

# Load the trained model
model = joblib.load("models/intent_model.pkl")

# Test sentences
test_sentences = [
    "I want to book an appointment",
    "What are the hospital timings?",
    "Where is the cardiology department?",
    "Is there an emergency department?",
    "How much does consultation cost?",
    "Can I cancel my appointment?"
]

# Predict intent for each sentence
for sentence in test_sentences:
    prediction = model.predict([sentence])[0]

    print(f"User: {sentence}")
    print(f"Intent: {prediction}")
    print()