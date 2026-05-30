# Health Prediction Application

## Overview

A Flask-based application that manages patient records and generates AI-powered health assessments using Google Gemini API.

## Features

* Create Patient Records
* View Patient Records
* Update Patient Records
* Delete Patient Records
* Dashboard Statistics
* Input Validation
* SQLite Database Storage
* AI-Powered Health Prediction

## Technologies Used

* Python
* Flask
* Flask-SQLAlchemy
* SQLite
* Bootstrap
* Google Gemini API

## Installation

1. Install dependencies

pip install -r requirements.txt

2. Create a .env file

GEMINI_API_KEY=YOUR_API_KEY

3. Run the application

python app.py

## Patient Information

The application stores:

* Full Name
* Date of Birth
* Email Address
* Glucose
* Haemoglobin
* Cholesterol
* AI Generated Remarks
