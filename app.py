from flask import Flask, render_template, request, redirect
from models import db, Patient

import os
import google.generativeai as genai
from dotenv import load_dotenv
from datetime import datetime

app = Flask(__name__)

# =========================
# GEMINI CONFIGURATION
# =========================

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-1.5-flash")

# =========================
# DATABASE CONFIG
# =========================

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


# =========================
# AI HEALTH PREDICTION
# =========================
def predict_health(glucose, haemoglobin, cholesterol):

    prompt = f"""
    Analyze the following patient blood test results.

    Glucose: {glucose}
    Haemoglobin: {haemoglobin}
    Cholesterol: {cholesterol}

    Predict possible health risks and provide a short health assessment.

    Keep the response under 40 words.
    """

    try:

        response = model.generate_content(prompt)

        return response.text.strip()

    except Exception as e:

        print("Gemini Error:", e)

        return "AI Prediction Failed"


# =========================
# CREATE DATABASE
# =========================

with app.app_context():
    db.create_all()


# =========================
# HOME PAGE
# =========================

@app.route("/")
def home():

    patients = Patient.query.all()

    total_patients = len(patients)

    healthy = sum(
        1 for p in patients
        if "healthy" in str(p.remarks).lower()
    )

    risky = total_patients - healthy

    return render_template(
        "index.html",
        patients=patients,
        total_patients=total_patients,
        healthy=healthy,
        risky=risky
    )


# =========================
# ADD PATIENT
# =========================

@app.route("/add", methods=["GET", "POST"])
def add():

    if request.method == "POST":

        fullname = request.form["fullname"]
        dob = request.form["dob"]
        email = request.form["email"]

        # EMAIL VALIDATION
        if "@" not in email:
            return "Invalid Email Address"

        # DOB VALIDATION
        try:

            dob_date = datetime.strptime(
                dob,
                "%Y-%m-%d"
            )

            if dob_date > datetime.now():
                return "Date of Birth cannot be in the future"

        except:
            return "Invalid Date Format"

        # BLOOD VALUE VALIDATION
        try:

            glucose = float(request.form["glucose"])
            haemoglobin = float(request.form["haemoglobin"])
            cholesterol = float(request.form["cholesterol"])

        except ValueError:

            return "Blood test values must be numeric"

        remarks = predict_health(
            glucose,
            haemoglobin,
            cholesterol
        )

        patient = Patient(
            fullname=fullname,
            dob=dob,
            email=email,
            glucose=glucose,
            haemoglobin=haemoglobin,
            cholesterol=cholesterol,
            remarks=remarks
        )

        db.session.add(patient)
        db.session.commit()

        return redirect("/")

    return render_template("add_patient.html")


# =========================
# EDIT PATIENT
# =========================

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):

    patient = db.session.get(Patient, id)

    if not patient:
        return redirect("/")

    if request.method == "POST":

        patient.fullname = request.form["fullname"]
        patient.dob = request.form["dob"]
        patient.email = request.form["email"]

        if "@" not in patient.email:
            return "Invalid Email Address"

        try:

            dob_date = datetime.strptime(
                patient.dob,
                "%Y-%m-%d"
            )

            if dob_date > datetime.now():
                return "Date of Birth cannot be in future"

        except:
            return "Invalid Date Format"

        try:

            patient.glucose = float(
                request.form["glucose"]
            )

            patient.haemoglobin = float(
                request.form["haemoglobin"]
            )

            patient.cholesterol = float(
                request.form["cholesterol"]
            )

        except ValueError:

            return "Blood test values must be numeric"

        patient.remarks = predict_health(
            patient.glucose,
            patient.haemoglobin,
            patient.cholesterol
        )

        db.session.commit()

        return redirect("/")

    return render_template(
        "edit_patient.html",
        patient=patient
    )


# =========================
# DELETE PATIENT
# =========================

@app.route("/delete/<int:id>")
def delete(id):

    patient = db.session.get(Patient, id)

    if patient:

        db.session.delete(patient)

        db.session.commit()

    return redirect("/")


# =========================
# RUN APP
# =========================

if __name__ == "__main__":
    app.run(debug=True)