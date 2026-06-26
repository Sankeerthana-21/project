from flask import Flask, request, jsonify, render_template
import pytesseract
from PIL import Image
import re
import pandas as pd
import fitz
import io

from risk import detect_health_risks, generate_health_recommendations
from ai_doctor import generate_ai_explanation, ai_chatbot
from health_score import calculate_health_score, health_status

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

app = Flask(__name__)


def extract_text_from_pdf(file_bytes):
    text = ""
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        for page in doc:
            page_text = page.get_text()
            if page_text.strip():
                text += page_text + "\n"
        if not text.strip():
            for page in doc:
                pix = page.get_pixmap()
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                text += pytesseract.image_to_string(img)
        doc.close()
    except Exception as e:
        text = ""
    return text


def extract_text_from_image(file_bytes):
    image = Image.open(io.BytesIO(file_bytes))
    return pytesseract.image_to_string(image)


def extract_parameters(text):
    extracted = []
    patterns = {
        "Hemoglobin":        r"Hemoglobin[:\s]+([\d\.]+)",
        "Glucose":           r"Glucose[:\s]+([\d\.]+)",
        "Cholesterol":       r"Cholesterol[:\s]+([\d\.]+)",
        "Blood Percentage":  r"Blood Percentage[:\s]+([\d\.]+)",
        "HbA1c":             r"(HbA1c|Blood Sugar Percentage).*?([\d\.]+)",
        "WBC":               r"(WBC|White Blood Cells)[:\s]+([\d\.]+)",
        "RBC":               r"(RBC|Red Blood Cells)[:\s]+([\d\.]+)",
        "Platelets":         r"(Platelets|Platelet Count)[:\s]+([\d\.]+)",
        "Triglycerides":     r"Triglycerides[:\s]+([\d\.]+)",
    }
    for param, pattern in patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            value = float(match.groups()[-1])
            extracted.append([param, value])
    return pd.DataFrame(extracted, columns=["Parameter", "Value"])


def predict_status_and_accuracy(parameter, value):
    ranges = {
        "Hemoglobin":       (12, 16),
        "Glucose":          (70, 110),
        "Cholesterol":      (125, 200),
        "Blood Percentage": (40, 50),
        "HbA1c":            (4, 5.6),
        "WBC":              (4000, 11000),
        "RBC":              (4.5, 5.9),
        "Platelets":        (150000, 450000),
        "Triglycerides":    (0, 150),
    }
    if parameter not in ranges:
        return "Unknown", "N/A"
    low, high = ranges[parameter]
    if low <= value <= high:
        status, accuracy = "Normal", 95
    elif value < low:
        status, accuracy = "Low", min(99, 80 + (low - value) * 2)
    else:
        status, accuracy = "High", min(99, 80 + (value - high) * 2)
    return status, f"{int(accuracy)}%"


def detect_diabetes(df):
    result = "No Diabetes Detected"
    for _, row in df.iterrows():
        if row["Parameter"] == "Glucose" and row["Value"] > 126:
            result = "Diabetes Likely"
        if row["Parameter"] == "HbA1c" and row["Value"] >= 6.5:
            result = "Diabetes Likely"
    return result


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    try:
        file = request.files.get("file")
        age = request.form.get("age", "N/A")
        gender = request.form.get("gender", "N/A")

        if not file:
            return jsonify({"error": "No file uploaded"}), 400

        file_bytes = file.read()
        mime = file.content_type

        if mime == "application/pdf":
            text = extract_text_from_pdf(file_bytes)
        else:
            text = extract_text_from_image(file_bytes)

        if not text.strip():
            return jsonify({"error": "Could not extract text from file"}), 400

        df = extract_parameters(text)

        if df.empty:
            return jsonify({"error": "No blood parameters detected in the report"}), 400

        predictions, accuracies = [], []
        for _, row in df.iterrows():
            s, a = predict_status_and_accuracy(row["Parameter"], row["Value"])
            predictions.append(s)
            accuracies.append(a)

        df["Prediction"] = predictions
        df["Accuracy"] = accuracies

        risks = detect_health_risks(df)
        recommendations = generate_health_recommendations(risks)
        score = calculate_health_score(df)
        status = health_status(score)
        ai_text = generate_ai_explanation(age, gender, df, risks)
        diabetes = detect_diabetes(df)

        parameters = [
            {
                "parameter": row["Parameter"],
                "value": row["Value"],
                "prediction": row["Prediction"],
                "accuracy": row["Accuracy"],
            }
            for _, row in df.iterrows()
        ]

        return jsonify({
            "age": age,
            "gender": gender,
            "extracted_text": text[:500],
            "parameters": parameters,
            "diabetes": diabetes,
            "risks": risks,
            "recommendations": recommendations,
            "health_score": score,
            "health_status": status,
            "ai_explanation": ai_text,
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    question = data.get("question", "")
    response = ai_chatbot(question)
    return jsonify({"response": response})


if __name__ == "__main__":
    app.run(debug=True)
