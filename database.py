import os
import psycopg
from psycopg.rows import dict_row

DATABASE_URL = os.environ.get("DATABASE_URL")


def get_conn():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL não definida no ambiente.")
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def init_db():
    conn = get_conn()
    cur = conn.cursor()

    # Lotes (histórico por protocolo)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS tabela_lotes (
        id SERIAL PRIMARY KEY,
        protocolo TEXT NOT NULL UNIQUE,
        data_hora TIMESTAMP NOT NULL DEFAULT NOW(),
        total_arquivos INTEGER NOT NULL,
        processados_ok INTEGER NOT NULL,
        processados_erro INTEGER NOT NULL,
        lista_arquivos TEXT NOT NULL,
        observacoes TEXT
    );
    """)

    # Registros (uma linha por PDF)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS tabela_registros (
        id SERIAL PRIMARY KEY,
        protocolo TEXT NOT NULL,
        ordem INTEGER NOT NULL,
        unidade1 TEXT,
        unidade2 TEXT,
        unidade3 TEXT,
        bo1 TEXT,
        bo2 TEXT,
        natureza1 TEXT,
        natureza2 TEXT,
        natureza3 TEXT,
        tipo_veiculo TEXT,
        placa TEXT,
        chassi TEXT,
        ano_fab_modelo TEXT,
        tipo_documento TEXT,
        arquivo TEXT NOT NULL,
        texto_pdf TEXT NOT NULL,
        criado_em TIMESTAMP NOT NULL DEFAULT NOW()
    );
    """)

    conn.commit()
    cur.close()
    conn.close()
