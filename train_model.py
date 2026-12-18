
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report


# 1. Load original training data
data = pd.read_csv("data/intents.csv")

X = data["text"]
y = data["intent"]


# 2. Split original data BEFORE augmentation
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)


# 3. Load augmented examples
augmented_data = pd.read_csv("data/intents_augmented.csv")

# Add augmented examples only to training data
X_train = pd.concat(
    [X_train, augmented_data["text"]],
    ignore_index=True
)

y_train = pd.concat(
    [y_train, augmented_data["intent"]],
    ignore_index=True
)


# 4. Create TF-IDF + LinearSVC model
model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2)
        )
    ),
    (
        "classifier",
        LinearSVC()
    )
])


# 5. Train model
model.fit(X_train, y_train)


# 6. Evaluate on untouched original test data
predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("Training examples:", len(X_train))
print("Testing examples:", len(X_test))
print("Model Accuracy:", accuracy)

print("\nClassification Report:")
print(classification_report(
    y_test,
    predictions,
    zero_division=0
))


# 7. Save model
joblib.dump(model, "models/intent_model.pkl")

print("\nModel saved successfully!")
