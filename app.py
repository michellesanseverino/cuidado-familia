import os
import streamlit as st
import crud
import ocr
from datetime import datetime
from tts import generate_all_pending_voice_alerts

st.set_page_config(
    page_title="Gestão de Saúde Familiar",
    page_icon="🏥",
    layout="wide"
)

st.title("🏥 Gestão de Saúde Familiar")
st.caption("Acompanhamento de medicamentos, estoque, consultas e laudos de exames.")

st.divider()

# Criação correta das 3 abas
tab_meds, tab_appointments, tab_exams = st.tabs([
    "💊 Medicamentos & Doses", 
    "📅 Agenda de Consultas", 
    "📂 Central de Exames"
])

# ==========================================
# ABA 1: MEDICAMENTOS E DOSES
# ==========================================
with tab_meds:
    col_doses, col_stock = st.columns([2, 1])

    with col_doses:
        st.subheader("📋 Doses Pendentes")
        
        if st.button("🔊 Gerar/Atualizar Áudios de Alerta (Para o Pai)"):
            with st.spinner("Gerando arquivos de áudio..."):
                audio_files = generate_all_pending_voice_alerts(language="pt")
                st.success(f"{len(audio_files)} áudio(s) gerado(s) com sucesso!")

        pending_doses = crud.get_pending_doses_for_today()

        if not pending_doses:
            st.info("Nenhuma dose pendente cadastrada no momento.")
        else:
            for dose in pending_doses:
                dose_id = dose["dose_id"]
                med_name = dose["medication_name"]
                dosage = dose["dosage"]
                scheduled_time = dose["scheduled_time"].split(" ")[-1][:5]
                instructions = dose["instructions"] or "Sem instruções adicionais."

                with st.container(border=True):
                    st.markdown(f"### **{med_name}** - {dosage}")
                    st.write(f"⏰ **Horário:** {scheduled_time}")
                    st.write(f"📝 **Instruções:** {instructions}")

                    audio_filename = f"alert_dose_{dose_id}.mp3"
                    try:
                        with open(audio_filename, "rb") as audio_file:
                            st.audio(audio_file.read(), format="audio/mp3")
                    except FileNotFoundError:
                        st.caption("Clique no botão acima para gerar o áudio deste remédio.")

                    if st.button(f"✅ Confirmar Dose Tomada", key=f"confirm_{dose_id}"):
                        success = crud.mark_dose_as_taken(dose_history_id=dose_id, confirmed_by="APP_MOTHER")
                        if success:
                            st.success(f"Dose de {med_name} confirmada!")
                            st.rerun()

    with col_stock:
        st.subheader("⚠️ Alertas de Estoque Baixo")
        low_stock_items = crud.get_low_stock_medications()

        if not low_stock_items:
            st.success("Todos os remédios estão com estoque adequado!")
        else:
            for item in low_stock_items:
                with st.container(border=True):
                    st.error(f"**{item['name']}** ({item['dosage']})")
                    st.write(f"📦 **Estoque atual:** {item['current_stock']} un.")
                    st.write(f"🔻 **Mínimo:** {item['min_stock']} un.")


# ==========================================
# ABA 2: CONSULTAS MÉDICAS
# ==========================================
with tab_appointments:
    col_list, col_form = st.columns([2, 1])

    with col_list:
        st.subheader("🗓️ Próximas Consultas e Agendamentos")
        upcoming_appointments = crud.get_upcoming_appointments(patient_id=1)

        if not upcoming_appointments:
            st.info("Nenhuma consulta futura agendada.")
        else:
            for appt in upcoming_appointments:
                with st.container(border=True):
                    st.markdown(f"### 🩺 **{appt['doctor_specialty']}**")
                    st.write(f"📅 **Data/Hora:** {appt['appointment_time']}")
                    st.write(f"📍 **Local:** {appt['location']}")
                    
                    if appt['preparation_instructions']:
                        st.warning(f"⚠️ **Preparo / Instruções:** {appt['preparation_instructions']}")

    with col_form:
        st.subheader("➕ Agendar Nova Consulta")
        with st.form("add_appointment_form"):
            specialty = st.text_input("Médico / Especialidade", placeholder="Ex: Cardiologia - Dra. Ana")
            app_date = st.date_input("Data da Consulta")
            app_time = st.time_input("Horário da Consulta")
            location = st.text_input("Local", placeholder="Ex: Hospital São Lucas - Sala 302")
            instructions = st.text_area("Instruções de Preparo (Opcional)", placeholder="Ex: Jejum de 8h, levar exames recentes.")

            submitted = st.form_submit_button("Agendar Consulta")
            if submitted:
                if specialty and location:
                    formatted_datetime = f"{app_date.strftime('%Y-%m-%d')} {app_time.strftime('%H:%M')}"
                    success = crud.create_appointment(
                        patient_id=1,
                        doctor_specialty=specialty,
                        appointment_time=formatted_datetime,
                        location=location,
                        preparation_instructions=instructions
                    )
                    if success:
                        st.success("Consulta agendada com sucesso!")
                        st.rerun()
                    else:
                        st.error("Erro ao salvar a consulta no banco de dados.")
                else:
                    st.error("Por favor, preencha pelo menos a Especialidade e o Local.")


# ==========================================
# ABA 3: CENTRAL DE EXAMES (OCR)
# ==========================================
with tab_exams:
    col_exams_list, col_exams_upload = st.columns([2, 1])

    with col_exams_upload:
        st.subheader("📤 Enviar Novo Exame")
        
        exam_type = st.text_input("Tipo de Exame", placeholder="Ex: Ressonância Magnética de Crânio")
        exam_date = st.date_input("Data da Realização do Exame")
        report_summary = st.text_area("Resumo / Observações Médicas", placeholder="Ex: Exame estável, sem novas lesões pós-AVC.")
        uploaded_file = st.file_uploader("Selecione a Imagem ou Laudo (PNG, JPG)", type=["png", "jpg", "jpeg"])

        if st.button("Processar e Salvar Exame"):
            if uploaded_file and exam_type:
                os.makedirs("uploads", exist_ok=True)
                file_path = os.path.join("uploads", uploaded_file.name)
                
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())

                with st.spinner("Extraindo texto do laudo via OCR..."):
                    extracted_text = ocr.extract_text_from_image(file_path)

                success = crud.save_medical_exam(
                    patient_id=1,
                    exam_type=exam_type,
                    exam_date=exam_date.strftime("%Y-%m-%d"),
                    file_path=file_path,
                    ocr_text=extracted_text,
                    report_summary=report_summary
                )

                if success:
                    st.success("Exame processado e salvo com sucesso!")
                    st.rerun()
                else:
                    st.error("Erro ao salvar o exame no banco de dados.")
            else:
                st.warning("Por favor, preencha o Tipo de Exame e envie o arquivo da imagem.")

    with col_exams_list:
        st.subheader("📄 Histórico de Exames Cadastrados")
        exams = crud.get_medical_exams(patient_id=1)

        if not exams:
            st.info("Nenhum exame cadastrado no histórico.")
        else:
            for exam in exams:
                with st.container(border=True):
                    st.markdown(f"### 📋 **{exam['exam_type']}**")
                    st.write(f"📅 **Data:** {exam['exam_date']}")
                    
                    if exam['report_summary']:
                        st.write(f"📝 **Resumo:** {exam['report_summary']}")

                    with st.expander("🔍 Ver Texto Completo Extraído (OCR)"):
                        st.text(exam['ocr_text'] if exam['ocr_text'] else "Nenhum texto identificado na imagem.")