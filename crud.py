import sqlite3
from datetime import datetime
from database import get_connection

def mark_dose_as_taken(dose_history_id: int, confirmed_by: str = "APP_MOTHER") -> bool:
    """
    Marks a scheduled dose as TAKEN, records the current timestamp,
    and automatically decrements 1 unit from the corresponding medication's stock.
    """
    conn = get_connection()
    cursor = conn.cursor()

    try:
        # 1. Fetch prescription_id associated with this dose
        cursor.execute("""
            SELECT prescription_id, status FROM dose_history WHERE id = ?
        """, (dose_history_id,))
        row = cursor.fetchone()

        if not row:
            print(f"Error: Dose ID {dose_history_id} not found.")
            return False

        prescription_id, current_status = row

        if current_status == "TAKEN":
            print(f"Dose ID {dose_history_id} is already marked as TAKEN.")
            return False

        # 2. Update dose_history record
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("""
            UPDATE dose_history
            SET status = 'TAKEN', taken_time = ?, confirmed_by = ?
            WHERE id = ?
        """, (now_str, confirmed_by, dose_history_id))

        # 3. Fetch medication_id to decrement stock
        cursor.execute("""
            SELECT medication_id FROM prescriptions WHERE id = ?
        """, (prescription_id,))
        med_row = cursor.fetchone()

        if med_row:
            medication_id = med_row[0]
            # 4. Decrement stock by 1 (ensuring stock doesn't go below 0)
            cursor.execute("""
                UPDATE medications
                SET current_stock = MAX(0, current_stock - 1)
                WHERE id = ?
            """, (medication_id,))

        conn.commit()
        print(f"Dose {dose_history_id} confirmed as TAKEN. Stock updated successfully.")
        return True

    except sqlite3.Error as e:
        conn.rollback()
        print(f"Database error: {e}")
        return False
    finally:
        conn.close()


def get_low_stock_medications() -> list:
    """
    Returns a list of medications where current_stock is less than or equal to min_stock.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, dosage, current_stock, min_stock, usage_instructions
        FROM medications
        WHERE current_stock <= min_stock
    """)
    rows = cursor.fetchall()
    conn.close()

    low_stock_items = []
    for row in rows:
        low_stock_items.append({
            "id": row[0],
            "name": row[1],
            "dosage": row[2],
            "current_stock": row[3],
            "min_stock": row[4],
            "usage_instructions": row[5]
        })

    return low_stock_items


def get_pending_doses_for_today() -> list:
    """
    Returns all pending doses scheduled for the current date.
    """
    conn = get_connection()
    cursor = conn.cursor()

    today_str = datetime.now().strftime("%Y-%m-%d")

    cursor.execute("""
        SELECT 
            dh.id AS dose_id,
            m.name AS medication_name,
            m.dosage,
            dh.scheduled_time,
            dh.status,
            m.usage_instructions
        FROM dose_history dh
        JOIN prescriptions p ON dh.prescription_id = p.id
        JOIN medications m ON p.medication_id = m.id
        WHERE DATE(dh.scheduled_time) = ? AND dh.status = 'PENDING'
        ORDER BY dh.scheduled_time ASC
    """, (today_str,))

    rows = cursor.fetchall()
    conn.close()

    pending_doses = []
    for row in rows:
        pending_doses.append({
            "dose_id": row[0],
            "medication_name": row[1],
            "dosage": row[2],
            "scheduled_time": row[3],
            "status": row[4],
            "instructions": row[5]
        })

    return pending_doses

def get_upcoming_appointments(patient_id: int = 1) -> list:
    """
    Returns all upcoming scheduled medical appointments for a given patient.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, doctor_specialty, appointment_time, location, preparation_instructions, status
        FROM appointments
        WHERE patient_id = ? AND status = 'SCHEDULED'
        ORDER BY appointment_time ASC
    """, (patient_id,))

    rows = cursor.fetchall()
    conn.close()

    appointments = []
    for row in rows:
        appointments.append({
            "id": row[0],
            "doctor_specialty": row[1],
            "appointment_time": row[2],
            "location": row[3],
            "preparation_instructions": row[4],
            "status": row[5]
        })

    return appointments


def create_appointment(patient_id: int, doctor_specialty: str, appointment_time: str, location: str, preparation_instructions: str = "") -> bool:
    """
    Saves a new medical appointment to the database.
    appointment_time format: 'YYYY-MM-DD HH:MM'
    """
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO appointments (patient_id, doctor_specialty, appointment_time, location, preparation_instructions, status)
            VALUES (?, ?, ?, ?, ?, 'SCHEDULED')
        """, (patient_id, doctor_specialty, appointment_time, location, preparation_instructions))

        conn.commit()
        return True
    except sqlite3.Error as e:
        conn.rollback()
        print(f"Error creating appointment: {e}")
        return False
    finally:
        conn.close()

def save_medical_exam(patient_id: int, exam_type: str, exam_date: str, file_path: str, ocr_text: str, report_summary: str = "") -> bool:
    """
    Salva os dados do exame e o texto extraído via OCR na tabela medical_exams.
    """
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO medical_exams (patient_id, exam_type, exam_date, file_path, ocr_text, report_summary)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (patient_id, exam_type, exam_date, file_path, ocr_text, report_summary))

        conn.commit()
        return True
    except sqlite3.Error as e:
        conn.rollback()
        print(f"Erro ao salvar exame: {e}")
        return False
    finally:
        conn.close()


def get_medical_exams(patient_id: int = 1) -> list:
    """
    Retorna todo o histórico de exames cadastrados para o paciente.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, exam_type, exam_date, file_path, ocr_text, report_summary
        FROM medical_exams
        WHERE patient_id = ?
        ORDER BY exam_date DESC
    """, (patient_id,))

    rows = cursor.fetchall()
    conn.close()

    exams = []
    for row in rows:
        exams.append({
            "id": row[0],
            "exam_type": row[1],
            "exam_date": row[2],
            "file_path": row[3],
            "ocr_text": row[4],
            "report_summary": row[5]
        })

    return exams

if __name__ == "__main__":
    print("--- Testing Low Stock Medications ---")
    low_stock = get_low_stock_medications()
    print(f"Items requiring restock: {low_stock}")

    print("\n--- Testing Pending Doses ---")
    pending = get_pending_doses_for_today()
    print(f"Pending doses for today: {pending}")