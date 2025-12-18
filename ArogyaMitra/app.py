from flask import Flask, render_template, request
import os
import pickle
import numpy as np
from scipy.sparse import hstack

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

print("🔹 Flask app created")

# Load model lazily (ONLY once)
model = None
vectorizer = None

def load_model():
    global model, vectorizer
    if model is None or vectorizer is None:
        print("🔹 Loading ML model...")
        model = pickle.load(open(os.path.join(BASE_DIR, "severity_model.pkl"), "rb"))
        vectorizer = pickle.load(open(os.path.join(BASE_DIR, "vectorizer.pkl"), "rb"))
        print("✅ Model loaded successfully")

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():
    from deep_translator import GoogleTranslator  # IMPORT HERE (IMPORTANT)

    load_model()  # load model only when needed

    name = request.form["name"]
    symptoms = request.form["symptoms"]
    duration = float(request.form["duration"])
    lang = request.form["language"]

    print("🔹 Translating symptoms...")
    to_en = GoogleTranslator(source="auto", target="en")
    symptoms_en = to_en.translate(symptoms)

    text_vec = vectorizer.transform([symptoms_en])
    X = hstack([text_vec, np.array([[duration]])])

    pred = model.predict(X)[0]
    prob = round(model.predict_proba(X)[0][pred] * 100, 2)

    if pred == 1:
        severity = "Severe"
        result_en = "Severe condition detected. Please consult a doctor immediately."
    else:
        severity = "Mild"
        result_en = "Mild condition detected. Basic medicines and rest are advised."

    if lang == "hi":
        to_hi = GoogleTranslator(source="en", target="hi")
        result = to_hi.translate(result_en)
    else:
        result = result_en

    return render_template(
        "result.html",
        name=name,
        severity=severity,
        prob=prob,
        result=result,
        lang=lang
    )

@app.route("/appointment")
def appointment():
    return render_template("appointment.html")

if __name__ == "__main__":
    print("🚀 Starting Flask server...")
    app.run(debug=True)