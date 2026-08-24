import sqlite3
from gtts import gTTS
from database import get_connection

def generate_all_pending_voice_alerts(language: str = "pt") -> list:
    """
    Fetches all PENDING doses from the database regardless of the date 
    and generates MP3 audio files using gTTS.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            dh.id AS dose_id,
            m.name AS medication_name,
            m.dosage,
            dh.scheduled_time,
            m.usage_instructions
        FROM dose_history dh
        JOIN prescriptions p ON dh.prescription_id = p.id
        JOIN medications m ON p.medication_id = m.id
        WHERE dh.status = 'PENDING'
        ORDER BY dh.scheduled_time ASC
    """)
    rows = cursor.fetchall()
    conn.close()

    generated_files = []

    if not rows:
        message = "Não há remédios pendentes." if language == "pt" else "There are no pending medications."
        file_path = "no_pending_doses.mp3"
        tts = gTTS(text=message, lang=language, slow=False)
        tts.save(file_path)
        print(f"Generated default alert: {file_path}")
        return [file_path]

    for row in rows:
        dose_id, med_name, dosage, scheduled_time, instructions = row
        time_str = scheduled_time.split(" ")[-1][:5]
        instructions = instructions or ""

        if language == "pt":
            text = (
                f"Atenção. Hora do remédio {med_name}, dosagem {dosage}. "
                f"Horário agendado: {time_str}. {instructions}"
            )
        else:
            text = (
                f"Attention. Time for medication {med_name}, dosage {dosage}. "
                f"Scheduled time: {time_str}. {instructions}"
            )

        output_filename = f"alert_dose_{dose_id}.mp3"
        tts = gTTS(text=text, lang=language, slow=False)
        tts.save(output_filename)
        print(f"Audio alert generated successfully: {output_filename}")
        generated_files.append(output_filename)

    return generated_files


if __name__ == "__main__":
    print("--- Generating Audio Notifications for All Pending Doses ---")
    files = generate_all_pending_voice_alerts(language="pt")
    print(f"Total audio files generated: {len(files)}")