
import re
import html
import json
import joblib
from pathlib import Path

# Locate the project root and exported model files
BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"

# Load the trained objects once when the module is imported
tfidf = joblib.load(MODELS_DIR / "tfidf_vectorizer.pkl")
model = joblib.load(MODELS_DIR / "svm_model.pkl")

with open(MODELS_DIR / "config.json", "r") as f:
    config = json.load(f)

THRESHOLD = config["threshold"]


def clean_review(text):
    """Apply the same preprocessing used during model training."""
    text = html.unescape(text)
    text = text.lower()
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def predict_review(review):
    """Predict whether a Steam review is recommended."""

    if not isinstance(review, str) or not review.strip():
        raise ValueError("Review must be a non-empty string.")

    cleaned = clean_review(review)

    if not cleaned or not re.search(r"[a-zA-Z0-9]", cleaned):
        raise ValueError("Please enter a valid review containing text.")

    # Convert the review into TF-IDF features
    features = tfidf.transform([cleaned])

    # Get the SVM decision score
    score = float(model.decision_function(features)[0])

    # Apply the threshold selected on validation data
    prediction = 1 if score >= THRESHOLD else 0

    return {
        "prediction": prediction,
        "label": config["labels"][str(prediction)],
        "score": score
    }
