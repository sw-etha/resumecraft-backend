"""ResumeCraft backend: ATS keyword checker (Flask).

Run in IDLE: open this file and press F5.
Server address: http://127.0.0.1:5000
"""
import re
from collections import Counter

from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # allows your GitHub Pages website to call this server

PHRASES = [
    "power bi", "machine learning", "data analysis", "data analytics",
    "data visualization", "data visualisation", "data cleaning", "data science",
    "deep learning", "problem solving", "project management",
    "communication skills", "microsoft excel", "advanced excel",
    "statistical analysis", "exploratory data analysis",
    "natural language processing",
]

SHORT_TERMS = {"bi", "ml", "ai", "r", "c"}

STOP = set(
    "about above after again against also among and any are because been being "
    "below between both but can candidate candidates company could description "
    "different each experience from have help including into job jobs knowledge "
    "looking more most must need needed other our role should skills skill such "
    "than that their them there these they this those through using various "
    "very want well what when where which while will with work working years "
    "your required requirements strong ability good able team data plus".split()
)


def normalise(text):
    """Lowercase the text and join known phrases, e.g. 'power bi' -> 'power-bi'."""
    text = text.lower()
    for phrase in PHRASES:
        text = text.replace(phrase, phrase.replace(" ", "-"))
    return text


def tokens(text):
    """Split text into keywords."""
    found = re.findall(r"[a-z][a-z0-9+#.\-]*", normalise(text))
    cleaned = [w.rstrip(".-") for w in found]
    return [w for w in cleaned if len(w) > 2 or w in SHORT_TERMS]


def analyse(jd, resume):
    """Compare a job description with resume text and return the result."""
    counts = Counter(w for w in tokens(jd) if w not in STOP)
    terms = [w for w, _ in counts.most_common(24)]
    resume_words = set(tokens(resume))
    matched = [w for w in terms if w in resume_words or w.rstrip("s") in resume_words]
    missing = [w for w in terms if w not in matched]
    score = round(len(matched) / len(terms) * 100) if terms else 0
    show = lambda words: [w.replace("-", " ") for w in words]
    return {"score": score, "matched": show(matched), "missing": show(missing)}


@app.get("/")
def home():
    return jsonify(status="ResumeCraft backend is running")


@app.post("/ats")
def ats():
    body = request.get_json(silent=True) or {}
    jd = body.get("jd", "").strip()
    resume = body.get("resume", "").strip()
    if not jd:
        return jsonify(error="Please send the job description in 'jd'."), 400
    return jsonify(analyse(jd, resume))


if __name__ == "__main__":
    app.run(debug=False)
