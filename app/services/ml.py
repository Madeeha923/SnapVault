import re
from typing import Tuple
from app.utils.classifier_loader import classifier_loader



# TEXT CLEANING

def clean_text(text: str) -> str:
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r'http\S+|www.\S+', '', text)
    text = re.sub(r'\S+@\S+', '', text)
    text = re.sub(r'[^a-zA-Z\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text



# ML SERVICE CLASS

class MLService:
    def __init__(self):
        # Load pre-trained model + vectorizer
        self.model, self.tfidf = classifier_loader.get_models()

        # Mapping numeric predictions → string labels
        self.label_map = {
            0: "business",
            1: "entertainment",
            2: "politics",
            3: "sport",
            4: "tech"
        }

    # MAIN PREDICTION FUNCTION
    def predict_category(self, text: str) -> Tuple[str, float]:
        cleaned = clean_text(text)
        vector = self.tfidf.transform([cleaned])

        pred_num = int(self.model.predict(vector)[0])   # numeric label
        category = self.label_map[pred_num]            # convert to string

        confidence = float(self.model.predict_proba(vector).max() * 100)

        return category, confidence

    # -------- TITLE + CONTENT CLASSIFICATION
    def classify_note(self, title: str, content: str) -> Tuple[str, float]:
        combined = f"{title} {content}"
        return self.predict_category(combined)


# Singleton instance available to routers
ml_service = MLService()
