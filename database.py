import sqlite3

DB_name = "cuidado_familia.db"

def get_connection():
    """Create a connection to the SQLite database."""
    conn = sqlite3.connect(DB_name)
    conn.execute("PRAGMA foreign_keys = ON;")  # Enable foreign key support
    return conn

def create_tables():
    """Create the necessary tables in the database."""
    conn = get_connection()
    cursor = conn.cursor()

    # Create the 'patience' table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS pacientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        data_nascimento TEXT,
        observacoes_medicas TEXT
    );
    """)
    
    # Create the 'medications' table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS medicamentos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        dosagem TEXT NOT NULL,
        estoque_atual INTEGER NOT NULL DEFAULT 0,
        estoque_minimo INTEGER NOT NULL DEFAULT 5,
        instrucoes_uso TEXT
    );
    """)
    
    # Create the 'prescriptions' table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS prescricoes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        paciente_id INTEGER NOT NULL,
        medicamento_id INTEGER NOT NULL,
        horario_inicio TEXT NOT NULL, -- Formato HH:MM
        frequencia_horas INTEGER NOT NULL, -- Ex: 8 para tomar de 8 em 8 horas
        data_inicio TEXT NOT NULL, -- Formato YYYY-MM-DD
        data_fim TEXT, -- Formato YYYY-MM-DD (NULL para uso contínuo)
        ativo INTEGER DEFAULT 1, -- 1 para Ativo, 0 para Inativo
        FOREIGN KEY (paciente_id) REFERENCES pacientes (id) ON DELETE CASCADE,
        FOREIGN KEY (medicamento_id) REFERENCES medicamentos (id) ON DELETE CASCADE
    );
    """)
    
    # Create the 'medication_logs' table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS historico_doses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        prescricao_id INTEGER NOT NULL,
        horario_previsto TEXT NOT NULL, -- Formato YYYY-MM-DD HH:MM:SS
        horario_tomado TEXT, -- Formato YYYY-MM-DD HH:MM:SS
        status TEXT NOT NULL DEFAULT 'PENDENTE', -- 'PENDENTE', 'TOMADO', 'ATRASADO', 'PERDIDO'
        confirmado_por TEXT, -- 'VOZ_PAI', 'APP_MAE', 'AUTOMATICO'
        FOREIGN KEY (prescricao_id) REFERENCES prescricoes (id) ON DELETE CASCADE
    );
    """)
    
    # Create the medical consultations table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS consultas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        paciente_id INTEGER NOT NULL,
        medico_especialidade TEXT NOT NULL,
        data_hora TEXT NOT NULL, -- Formato YYYY-MM-DD HH:MM
        local TEXT,
        preparo_instrucoes TEXT,
        status TEXT NOT NULL DEFAULT 'AGENDADA', -- 'AGENDADA', 'REALIZADA', 'CANCELADA'
        FOREIGN KEY (paciente_id) REFERENCES pacientes (id) ON DELETE CASCADE
    );
    """)
    
    # Create the medical exams table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS exames (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        paciente_id INTEGER NOT NULL,
        tipo_exame TEXT NOT NULL,
        data_realizacao TEXT NOT NULL, -- Formato YYYY-MM-DD
        arquivo_path TEXT,
        texto_ocr TEXT,
        resumo_laudo TEXT,
        FOREIGN KEY (paciente_id) REFERENCES pacientes (id) ON DELETE CASCADE
    );
    """)
    
    conn.commit()
    conn.close()
    
if __name__ == "__main__":
    create_tables()