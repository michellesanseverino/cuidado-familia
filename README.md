# 🏥 Family Caregiver & Health Management System

An accessible, voice-enabled healthcare management platform designed to assist elderly family members with visual and motor impairments—such as post-stroke recovery—and simplify daily routines for primary caregivers.

---

## 📌 Features

### 1. 💊 Medication & Stock Management
* **Dose Tracking:** Displays real-time scheduled doses and logs dose confirmation history.
* **Automated Stock Control:** Decrements inventory dynamically whenever a dose is confirmed (`TAKEN`).
* **Low Stock Alerts:** Highlights medications reaching critical threshold levels to prevent running out of essential prescriptions.

### 2. 🔊 Audio-First Accessibility (gTTS)
* **Voice Alerts:** Converts daily medication schedules into clear, natural Portuguese audio clips using Google Text-to-Speech (`gTTS`).
* **Tailored Guidance:** Announces medication name, dosage, time, and specific instructions (e.g., *"Take with water after lunch"*).

### 3. 🗓️ Medical Appointments Schedule
* **Upcoming Consultations:** Tracks doctors' specialties, dates, times, and clinic locations.
* **Preparation Reminders:** Highlights critical preparation requirements such as fasting or required medical documents.

### 4. 📂 Medical Reports & OCR (Computer Vision)
* **Exam Repository:** Stores digital copies (images/PDFs) of medical exams and lab reports.
* **Optical Character Recognition (OCR):** Uses `OpenCV` and `pytesseract` to scan exam images and extract raw report text automatically.

---

## 🛠️ Architecture & Tech Stack

* **Language:** Python 3.10+
* **Database:** SQLite (Relational schema with Foreign Key support enabled)
* **API Framework:** FastAPI & Pydantic (RESTful endpoints for integration)
* **User Interface:** Streamlit (3-tab interactive web dashboard)
* **Accessibility / Audio:** gTTS (Google Text-to-Speech)
* **Computer Vision / OCR:** OpenCV & PyTesseract

---

## 📁 Repository Structure

```text
cuidado-familia/
├── app.py           # Streamlit Web Dashboard (3 Tabs)
├── main.py          # FastAPI REST endpoints
├── crud.py          # Data Access Layer / Database helper functions
├── database.py      # SQLite schema definition and connections
├── seed.py          # Sample dataset for initial testing
├── tts.py           # Audio notification generator via gTTS
├── ocr.py           # Computer Vision / Text extraction module
├── requirements.txt # Python dependencies
└── README.md        # Project documentation