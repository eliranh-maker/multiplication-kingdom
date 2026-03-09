"""
Document Classifier for Tax Reports
Rule-based classification with ML upgrade path (TF-IDF + RandomForest)
"""

import re
import os
from typing import Dict, List, Optional, Tuple
from pathlib import Path


class DocumentClassifier:
    """
    Classifies Hebrew financial documents into 5 types:
    - טופס 106 (Form 106 - Salary)
    - שוק הון (Capital Market)
    - שכר דירה (Rent Income)
    - הכנסות מחו"ל (Foreign Income)
    - רווח והפסד עסקי (Business P&L)

    Uses rule-based keyword scoring by default.
    Can be upgraded to ML (TF-IDF + RandomForest) via train/load_model.
    """

    # Document type constants
    TYPE_FORM_106 = 'טופס 106'
    TYPE_CAPITAL_MARKET = 'שוק הון'
    TYPE_RENT = 'שכר דירה'
    TYPE_FOREIGN = 'הכנסות מחו"ל'
    TYPE_BUSINESS_PL = 'רווח והפסד עסקי'

    ALL_TYPES = [TYPE_FORM_106, TYPE_CAPITAL_MARKET, TYPE_RENT,
                 TYPE_FOREIGN, TYPE_BUSINESS_PL]

    # Keyword dictionaries: {type: [(keyword, weight), ...]}
    # Higher weight = stronger signal for that type
    KEYWORD_RULES = {
        TYPE_FORM_106: [
            ('טופס 106', 5),
            ('106', 3),
            ('תלוש שכר', 4),
            ('תלושי שכר', 4),
            ('משכורת', 3),
            ('שכר ברוטו', 4),
            ('שכר נטו', 4),
            ('ניכויים', 2),
            ('מעסיק', 3),
            ('מעביד', 3),
            ('ביטוח לאומי', 2),
            ('מס הכנסה', 2),
            ('קרן השתלמות', 3),
            ('פנסיה', 2),
            ('קופת גמל', 3),
            ('הפרשות', 2),
            ('שכר עבודה', 4),
            ('עובד', 2),
            ('מקום עבודה', 3),
            ('ריכוז שכר', 4),
        ],
        TYPE_CAPITAL_MARKET: [
            ('ניירות ערך', 5),
            ('דיבידנד', 5),
            ('דיבידנדים', 5),
            ('רווח הון', 5),
            ('רווחי הון', 5),
            ('מניות', 4),
            ('מניה', 3),
            ('אגח', 4),
            ('אג"ח', 4),
            ('קרן נאמנות', 4),
            ('קרנות נאמנות', 4),
            ('ריבית', 3),
            ('בורסה', 4),
            ('ברוקר', 3),
            ('תיק השקעות', 5),
            ('עמלת קנייה', 3),
            ('עמלת מכירה', 3),
            ('שוק ההון', 5),
            ('הפסד הון', 4),
            ('ני"ע', 4),
            ('אופציות', 3),
            ('תשואה', 3),
        ],
        TYPE_RENT: [
            ('שכר דירה', 5),
            ('שכירות', 4),
            ('דמי שכירות', 5),
            ('נכס מושכר', 5),
            ('הכנסה מדירה', 5),
            ('הכנסה משכירות', 5),
            ('חוזה שכירות', 4),
            ('משכיר', 3),
            ('שוכר', 3),
            ('דייר', 3),
            ('נכס מקרקעין', 3),
            ('השכרה', 4),
            ('השכרת דירה', 5),
            ('דירה להשכרה', 5),
            ('שכ"ד', 4),
            ('מושכר', 3),
        ],
        TYPE_FOREIGN: [
            ('חו"ל', 4),
            ('חול', 2),
            ('foreign', 3),
            ('הכנסה מחו"ל', 5),
            ('הכנסות מחו"ל', 5),
            ('מט"ח', 4),
            ('מטבע חוץ', 4),
            ('דולר', 3),
            ('אירו', 3),
            ('usd', 3),
            ('eur', 3),
            ('gbp', 3),
            ('dollar', 3),
            ('euro', 3),
            ('זיכוי מס זר', 5),
            ('מס זר', 4),
            ('אמנת מס', 4),
            ('תושב חוץ', 3),
            ('שער המרה', 3),
            ('foreign income', 4),
            ('overseas', 3),
        ],
        TYPE_BUSINESS_PL: [
            ('רווח והפסד', 5),
            ('דוח רווח', 4),
            ('עסק', 3),
            ('עוסק מורשה', 5),
            ('עוסק פטור', 5),
            ('חשבונית', 3),
            ('חשבוניות', 3),
            ('הוצאות', 2),
            ('הכנסות עסקיות', 5),
            ('הכנסה עסקית', 5),
            ('מע"מ', 3),
            ('עצמאי', 4),
            ('תיק עוסק', 5),
            ('עסקי', 3),
            ('ספרי חשבונות', 4),
            ('מאזן', 3),
            ('תזרים', 3),
            ('הוצאה מוכרת', 4),
            ('פחת', 3),
            ('הנהלת חשבונות', 3),
        ],
    }

    def __init__(self):
        """Initialize classifier with rule-based engine. ML model loaded separately."""
        self.ml_model = None
        self.vectorizer = None

    def classify(self, text: str) -> Dict:
        """
        Classify a document based on its text content.

        Args:
            text: OCR text of the document

        Returns:
            {type: str, confidence: float}
        """
        if not text or not text.strip():
            return {'type': 'לא מזוהה', 'confidence': 0.0}

        # Use ML model if available
        if self.ml_model is not None and self.vectorizer is not None:
            return self._ml_classify(text)

        # Fall back to rule-based
        return self._rule_based_classify(text)

    def _rule_based_classify(self, text: str) -> Dict:
        """
        Classify using keyword scoring.

        For each document type, count weighted keyword matches.
        Highest score wins. Confidence based on score separation.
        """
        text_lower = text.lower()
        scores = {}

        for doc_type, keywords in self.KEYWORD_RULES.items():
            score = 0
            for keyword, weight in keywords:
                # Count occurrences (case-insensitive)
                count = text_lower.count(keyword.lower())
                if count > 0:
                    # Diminishing returns for repeated matches
                    score += weight * min(count, 3)
            scores[doc_type] = score

        if not scores or max(scores.values()) == 0:
            return {'type': 'לא מזוהה', 'confidence': 0.0}

        # Sort by score descending
        sorted_types = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        best_type, best_score = sorted_types[0]
        second_score = sorted_types[1][1] if len(sorted_types) > 1 else 0

        # Calculate confidence
        if best_score > 0:
            # How much better is the top score vs second
            if second_score > 0:
                confidence = (best_score - second_score) / best_score
            else:
                confidence = 1.0

            # Cap confidence based on absolute score
            if best_score < 5:
                confidence = min(confidence, 0.4)
            elif best_score < 10:
                confidence = min(confidence, 0.7)

            confidence = round(max(confidence, 0.1), 2)
        else:
            confidence = 0.0

        return {
            'type': best_type,
            'confidence': confidence,
            'scores': {k: v for k, v in sorted_types if v > 0}
        }

    def _ml_classify(self, text: str) -> Dict:
        """
        Classify using trained ML model (TF-IDF + RandomForest).
        """
        try:
            features = self.vectorizer.transform([text])
            prediction = self.ml_model.predict(features)[0]
            probabilities = self.ml_model.predict_proba(features)[0]
            confidence = float(max(probabilities))

            return {
                'type': prediction,
                'confidence': round(confidence, 2)
            }
        except Exception as e:
            # Fall back to rule-based on ML failure
            result = self._rule_based_classify(text)
            result['ml_error'] = str(e)
            return result

    def train(self, texts: List[str], labels: List[str]):
        """
        Train ML classifier on labeled data.

        Args:
            texts: List of document texts
            labels: List of document type labels
        """
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.ensemble import RandomForestClassifier

        # TF-IDF vectorization
        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            ngram_range=(1, 2),  # Unigrams and bigrams
            min_df=2,
            max_df=0.95,
            analyzer='word',
            token_pattern=r'[\u0590-\u05FFa-zA-Z]{2,}',  # Hebrew + English words
        )

        features = self.vectorizer.fit_transform(texts)

        # Train RandomForest
        self.ml_model = RandomForestClassifier(
            n_estimators=100,
            max_depth=20,
            random_state=42,
            n_jobs=-1
        )
        self.ml_model.fit(features, labels)

    def save_model(self, path: str):
        """Save trained model and vectorizer to disk."""
        import joblib

        if self.ml_model is None or self.vectorizer is None:
            raise ValueError("No trained model to save. Call train() first.")

        os.makedirs(os.path.dirname(path) if os.path.dirname(path) else '.', exist_ok=True)

        joblib.dump({
            'model': self.ml_model,
            'vectorizer': self.vectorizer
        }, path)

    def load_model(self, path: str):
        """Load trained model and vectorizer from disk."""
        import joblib

        if not os.path.exists(path):
            raise FileNotFoundError(f"Model file not found: {path}")

        data = joblib.load(path)
        self.ml_model = data['model']
        self.vectorizer = data['vectorizer']


if __name__ == "__main__":
    classifier = DocumentClassifier()

    # Test with sample texts
    test_texts = [
        "טופס 106 ריכוז שכר שנתי שם המעסיק: חברה בע\"מ שכר ברוטו 180,000 ניכויים מס הכנסה ביטוח לאומי",
        "דוח שנתי ניירות ערך דיבידנד מניות רווח הון תיק השקעות בורסה קרן נאמנות",
        "הכנסה משכירות דמי שכירות חודשיים 5,000 ₪ חוזה שכירות נכס מושכר",
        "הכנסה מחו\"ל foreign income דולר USD זיכוי מס זר שער המרה",
        "דוח רווח והפסד עוסק מורשה הכנסות עסקיות מע\"מ חשבוניות הוצאות מוכרות",
    ]

    for text in test_texts:
        result = classifier.classify(text)
        print(f"Type: {result['type']:<20} Confidence: {result['confidence']:.2f}")
