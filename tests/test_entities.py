import spacy

# Load spaCy's English model
nlp = spacy.load("en_core_web_sm")

# Test sentence
text = "I want an appointment with Dr. Sharma on Monday in the cardiology department."

# Process the sentence
doc = nlp(text)

# Display detected entities
print("Detected Entities:\n")

for entity in doc.ents:
    print(f"Text: {entity.text}")
    print(f"Label: {entity.label_}")
    print()