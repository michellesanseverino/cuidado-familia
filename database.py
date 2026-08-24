import sqlite3

DB_NAME = "family_care.db"

def get_connection():
    """Returns a connection to the SQLite database with foreign key support enabled."""
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def create_tables():
    """Creates all required tables for the healthcare management and accessibility system."""
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Patients Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS patients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        birth_date TEXT,
        medical_notes TEXT
    );
    """)

    # 2. Medications Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS medications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        dosage TEXT NOT NULL,
        current_stock INTEGER NOT NULL DEFAULT 0,
        min_stock INTEGER NOT NULL DEFAULT 5,
        usage_instructions TEXT
    );
    """)

    # 3. Prescriptions Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS prescriptions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        medication_id INTEGER NOT NULL,
        start_time TEXT NOT NULL, -- Format HH:MM
        frequency_hours INTEGER NOT NULL, -- e.g., 8 for every 8 hours
        start_date TEXT NOT NULL, -- Format YYYY-MM-DD
        end_date TEXT, -- Format YYYY-MM-DD (NULL for continuous use)
        is_active INTEGER DEFAULT 1, -- 1 for True, 0 for False
        FOREIGN KEY (patient_id) REFERENCES patients (id) ON DELETE CASCADE,
        FOREIGN KEY (medication_id) REFERENCES medications (id) ON DELETE CASCADE
    );
    """)

    # 4. Dose History Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS dose_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        prescription_id INTEGER NOT NULL,
        scheduled_time TEXT NOT NULL, -- Format YYYY-MM-DD HH:MM:SS
        taken_time TEXT, -- Format YYYY-MM-DD HH:MM:SS
        status TEXT NOT NULL DEFAULT 'PENDING', -- 'PENDING', 'TAKEN', 'LATE', 'MISSED'
        confirmed_by TEXT, -- 'VOICE_FATHER', 'APP_MOTHER', 'AUTOMATIC'
        FOREIGN KEY (prescription_id) REFERENCES prescriptions (id) ON DELETE CASCADE
    );
    """)

    # 5. Appointments Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        doctor_specialty TEXT NOT NULL,
        appointment_time TEXT NOT NULL, -- Format YYYY-MM-DD HH:MM
        location TEXT,
        preparation_instructions TEXT,
        status TEXT NOT NULL DEFAULT 'SCHEDULED', -- 'SCHEDULED', 'COMPLETED', 'CANCELLED'
        FOREIGN KEY (patient_id) REFERENCES patients (id) ON DELETE CASCADE
    );
    """)

    # 6. Medical Exams Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS medical_exams (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        exam_type TEXT NOT NULL,
        exam_date TEXT NOT NULL, -- Format YYYY-MM-DD
        file_path TEXT,
        ocr_text TEXT,
        report_summary TEXT,
        FOREIGN KEY (patient_id) REFERENCES patients (id) ON DELETE CASCADE
    );
    """)

    conn.commit()
    conn.close()
    print("All tables created successfully!")

if __name__ == "__main__":
    create_tables()