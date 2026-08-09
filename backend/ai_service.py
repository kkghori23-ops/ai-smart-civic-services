"""
ai_service.py
AIService / AIAnalyzer class — the mandatory AI component of the project.

What it receives : raw complaint text (string), optionally an image path.
What it does      : 1) classifies the complaint into a civic category using a trained
                       ML model (TF-IDF + Multinomial Naive Bayes),
                    2) predicts a priority level (Low/Medium/High/Critical) using an
                       explainable keyword-severity scoring technique,
                    3) generates a short extractive summary for the service team.
What it returns   : dict with keys: category, priority, summary, confidence, keywords_found
Limitations       : the classifier is trained on a small seed dataset bundled with the
                    project (not a huge production corpus), so accuracy on very unusual
                    or multi-topic complaints will be lower. Priority scoring is
                    rule-based (explainable) rather than learned, by design, so its
                    output can be manually tuned by editing SEVERITY_KEYWORDS.
"""

import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline


class AIService:
    """Encapsulates every AI capability used by the civic-service platform."""

    # Small labeled seed dataset used to train the category classifier at startup.
    # In a real deployment this would be replaced/expanded with real historical complaints.
    TRAINING_DATA = [
        ("streetlight not working on main road", "Electricity"),
        ("power cut in the entire street since yesterday", "Electricity"),
        ("transformer sparking near the park", "Electricity"),
        ("electric pole is broken and wires are hanging", "Electricity"),
        ("no street light at night, very dark area", "Electricity"),

        ("garbage bin overflowing near market", "Waste"),
        ("trash not collected for a week", "Waste"),
        ("dead animal lying on the road smells bad", "Waste"),
        ("garbage dumped illegally on empty plot", "Waste"),
        ("waste collection truck never comes to our lane", "Waste"),

        ("big pothole on the highway causing accidents", "Road"),
        ("road is damaged and full of cracks", "Road"),
        ("broken footpath near the school", "Road"),
        ("speed breaker missing paint, invisible at night", "Road"),
        ("road caved in after the rain", "Road"),

        ("large water leak near the main road, traffic difficult", "Water"),
        ("no water supply in our area since two days", "Water"),
        ("water pipe burst flooding the street", "Water"),
        ("dirty contaminated water coming from the tap", "Water"),
        ("water tank overflowing wasting water", "Water"),

        ("drainage blocked and water is not flowing", "Drainage"),
        ("sewage overflow on the street, very unhygienic", "Drainage"),
        ("open manhole is dangerous for pedestrians", "Drainage"),
        ("drain water entering houses during rain", "Drainage"),
        ("clogged gutter causing bad smell", "Drainage"),

        ("unsafe dark alley with no security", "Safety"),
        ("stray dogs attacking people in the park", "Safety"),
        ("broken park equipment injuring children", "Safety"),
        ("illegal construction blocking emergency exit", "Safety"),
        ("open electric wire in public playground is dangerous", "Safety"),

        ("noise pollution from construction at night", "Other"),
        ("public park needs better maintenance", "Other"),
        ("stray cattle roaming and blocking traffic", "Other"),
        ("street vendor encroaching on the footpath", "Other"),
    ]

    # Keyword -> severity weight used for explainable rule-based priority scoring.
    SEVERITY_KEYWORDS = {
        "critical": 4, "danger": 4, "dangerous": 4, "fire": 4, "collapse": 4,
        "accident": 4, "injured": 4, "injury": 4, "electrocut": 4, "flood": 3,
        "burst": 3, "overflow": 2, "leak": 3, "sparking": 4, "exposed wire": 4,
        "blocked": 2, "urgent": 3, "emergency": 4, "no water": 3, "no power": 3,
        "since days": 2, "since a week": 3, "smell": 1, "broken": 2, "damaged": 2,
        "pothole": 2, "dark": 1, "unsafe": 3, "attack": 3, "children": 2,
    }

    def __init__(self):
        self.model = self._train_model()

    # ---------- 1. Category classification (trained ML model) ----------
    def _train_model(self):
        texts = [t for t, _ in self.TRAINING_DATA]
        labels = [c for _, c in self.TRAINING_DATA]
        pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1)),
            ("clf", MultinomialNB(alpha=0.3)),
        ])
        pipeline.fit(texts, labels)
        return pipeline

    def classify(self, text):
        """Returns (category, confidence 0-1)."""
        probs = self.model.predict_proba([text])[0]
        classes = self.model.classes_
        best_idx = probs.argmax()
        return str(classes[best_idx]), round(float(probs[best_idx]), 2)

    # ---------- 2. Priority prediction (explainable rule-based) ----------
    def predict_priority(self, text):
        """Scores the text against SEVERITY_KEYWORDS and maps the score to a priority band."""
        text_lower = text.lower()
        score = 0
        matched = []
        for keyword, weight in self.SEVERITY_KEYWORDS.items():
            if keyword in text_lower:
                score += weight
                matched.append(keyword)

        if score >= 7:
            priority = "Critical"
        elif score >= 4:
            priority = "High"
        elif score >= 2:
            priority = "Medium"
        else:
            priority = "Low"

        return priority, matched

    # ---------- 3. Summarization (extractive, explainable) ----------
    def summarize(self, text, category, priority):
        """Builds a short actionable one-line summary for the service team."""
        clean = re.sub(r"\s+", " ", text).strip()
        # take the first ~18 words as the core of the complaint
        words = clean.split(" ")
        short = " ".join(words[:18])
        if len(words) > 18:
            short += "..."
        return f"[{category} | {priority} priority] {short}"

    # ---------- Orchestration ----------
    def analyze(self, text):
        """Runs the full AI pipeline on a complaint and returns a structured result."""
        category, confidence = self.classify(text)
        priority, matched_keywords = self.predict_priority(text)
        summary = self.summarize(text, category, priority)
        return {
            "category": category,
            "priority": priority,
            "summary": summary,
            "confidence": confidence,
            "keywords_found": matched_keywords,
        }
