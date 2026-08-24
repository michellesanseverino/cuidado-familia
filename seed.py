import sqlite3
from database import get_connection, create_tables

def populate_database():
    # Garante que as tabelas existam antes de manipular os dados
    create_tables()

    conn = get_connection()
    cursor = conn.cursor()

    # Limpa dados existentes
    cursor.execute("DELETE FROM medical_exams;")
    cursor.execute("DELETE FROM appointments;")
    cursor.execute("DELETE FROM dose_history;")
    cursor.execute("DELETE FROM prescriptions;")
    cursor.execute("DELETE FROM medications;")
    cursor.execute("DELETE FROM patients;")

    # 1. Inserir Paciente
    cursor.execute("""
        INSERT INTO patients (name, birth_date, medical_notes)
        VALUES (?, ?, ?)
    """, ("Pai", "1958-05-15", "Histórico de AVC, hipertensão e limitação visual/motora."))
    
    patient_id = cursor.lastrowid

    # 2. Inserir Medicamentos (Nomes e instruções em Português)
    medications_data = [
        ("Losartana", "50mg", 30, 10, "Tomar pela manhã com água."),
        ("AAS Infantil", "100mg", 15, 7, "Tomar após o almoço."),
        ("Atorvastatina", "20mg", 4, 5, "Tomar à noite antes de dormir."),
        ("Sinvastatina", "40mg", 20, 5, "Tomar à noite.")
    ]

    medication_ids = {}
    for name, dosage, current_stock, min_stock, instructions in medications_data:
        cursor.execute("""
            INSERT INTO medications (name, dosage, current_stock, min_stock, usage_instructions)
            VALUES (?, ?, ?, ?, ?)
        """, (name, dosage, current_stock, min_stock, instructions))
        medication_ids[name] = cursor.lastrowid

    # 3. Inserir Prescrições
    prescriptions_data = [
        (patient_id, medication_ids["Losartana"], "08:00", 24, "2026-08-01", None, 1),
        (patient_id, medication_ids["AAS Infantil"], "12:00", 24, "2026-08-01", None, 1),
        (patient_id, medication_ids["Atorvastatina"], "20:00", 24, "2026-08-01", None, 1)
    ]

    prescription_ids = []
    for p_id, m_id, start_t, freq, start_d, end_d, active in prescriptions_data:
        cursor.execute("""
            INSERT INTO prescriptions (patient_id, medication_id, start_time, frequency_hours, start_date, end_date, is_active)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (p_id, m_id, start_t, freq, start_d, end_d, active))
        prescription_ids.append(cursor.lastrowid)

    # 4. Inserir Histórico de Doses
    dose_history_data = [
        (prescription_ids[0], "2026-08-24 08:00:00", "2026-08-24 08:05:00", "TAKEN", "VOICE_FATHER"),
        (prescription_ids[1], "2026-08-24 12:00:00", "2026-08-24 12:10:00", "TAKEN", "APP_MOTHER"),
        (prescription_ids[2], "2026-08-24 20:00:00", None, "PENDING", None)
    ]

    for prescr_id, sched_t, taken_t, status, conf in dose_history_data:
        cursor.execute("""
            INSERT INTO dose_history (prescription_id, scheduled_time, taken_time, status, confirmed_by)
            VALUES (?, ?, ?, ?, ?)
        """, (prescr_id, sched_t, taken_t, status, conf))

    conn.commit()
    conn.close()
    print("Banco de dados atualizado com sucesso em Português!")

if __name__ == "__main__":
    populate_database()