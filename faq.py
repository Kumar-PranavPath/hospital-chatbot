import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# -----------------------------------
# Load FAQ data
# -----------------------------------

data = pd.read_csv("data/faqs.csv")

questions = data["question"]
answers = data["answer"]


# -----------------------------------
# Create TF-IDF vectors
# -----------------------------------

vectorizer = TfidfVectorizer(
    lowercase=True,
    ngram_range=(1, 2)
)

faq_vectors = vectorizer.fit_transform(questions)


# -----------------------------------
# Find FAQ answer
# -----------------------------------

def get_faq_answer(user_question):

    user_vector = vectorizer.transform([user_question])

    similarities = cosine_similarity(
        user_vector,
        faq_vectors
    )[0]

    best_index = similarities.argmax()
    best_score = similarities[best_index]

    # Minimum similarity required
    if best_score < 0.45:
        return (
            "Sorry, I don't have information about that.",
            best_score
        )

    return (
        answers.iloc[best_index],
        best_score
    )


# -----------------------------------
# Test FAQ system
# -----------------------------------

if __name__ == "__main__":

    questions_to_test = [
        "When can I visit patients?",
        "Where is cardiology?",
        "How much does a doctor consultation cost?",
        "Is there an emergency service?"
    ]

    for question in questions_to_test:

        answer, score = get_faq_answer(question)

        print("User:", question)
        print("Bot:", answer)
        print("Similarity:", round(score, 2))
        print()