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
    "your required requirements strong ability good able team data plus "
    # extra filler words
    "for the you join make makes better collect responsibilities responsibility "
    "ideal across within over under out off all its his her him she who whom "
    "was were has had did does done get gets got how why its not nor yet "
    "one two use used uses also etc related field degree bachelor master "
    "relevant preferred bonus opportunity opportunities environment "
    "making build building takes take like likes able across daily day "
    "business decisions decision stakeholders cross functional".split()
)


def normalise(text):
    """Lowercase, unify spelling, and join known phrases ('power bi' -> 'power-bi')."""
    text = text.lower()
    text = text.replace("analyse", "analyze").replace("visualisation", "visualization")
    for phrase in PHRASES:
        phrase = phrase.replace("visualisation", "visualization")
        text = text.replace(phrase, phrase.replace(" ", "-"))
    return text


def stem(word):
    """Very simple word-form handling: queries/query, analyzed/analyze."""
    if "-" in word or len(word) <= 4:
        return word
    if word.endswith("ies") and len(word) > 5:
        return word[:-3] + "y"
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) > len(suffix) + 3:
            return word[: -len(suffix)]
    return word


def tokens(text):
    """Split text into keywords."""
    found = re.findall(r"[a-z][a-z0-9+#.\-]*", normalise(text))
    cleaned = [w.rstrip(".-") for w in found]
    return [w for w in cleaned if len(w) > 2 or w in SHORT_TERMS]


def analyse(jd, resume):
    """Compare a job description with resume text and return the result."""
    words = [w for w in tokens(jd) if w not in STOP]

    counts = Counter(stem(w) for w in words)
    shown = {}
    for w in words:
        shown.setdefault(stem(w), w)  # remember how the word first appeared

    terms = [s for s, _ in counts.most_common(24)]
    resume_stems = {stem(w) for w in tokens(resume)}

    matched = [s for s in terms if s in resume_stems]
    missing = [s for s in terms if s not in resume_stems]
    score = round(len(matched) / len(terms) * 100) if terms else 0

    show = lambda items: [shown[s].replace("-", " ") for s in items]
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
    app.run(debug=True)
