import json
from database import get_conn


def inserir_lote(protocolo, total, ok, erro, lista, obs):
    conn = get_conn()
    cur = conn.cursor()

    # Serializa a lista de arquivos para texto (JSON)
    lista_json = json.dumps(lista, ensure_ascii=False)

    cur.execute("""
        INSERT INTO tabela_lotes
        (protocolo, total_arquivos, processados_ok, processados_erro, lista_arquivos, observacoes)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (protocolo, total, ok, erro, lista_json, obs))

    conn.commit()
    cur.close()
    conn.close()


def inserir_registro(protocolo, ordem, dados, arquivo, texto):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO tabela_registros
        (protocolo, ordem, unidade1, unidade2, unidade3, bo1, bo2, natureza1,
         natureza2, natureza3, tipo_veiculo, placa, chassi, ano_fab_modelo,
         tipo_documento, arquivo, texto_pdf)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        protocolo, ordem,
        dados.get("unidade1", ""), dados.get("unidade2", ""), dados.get("unidade3", ""),
        dados.get("bo1", ""), dados.get("bo2", ""),
        dados.get("natureza1", ""), dados.get("natureza2", ""), dados.get("natureza3", ""),
        dados.get("tipo_veiculo", ""), dados.get("placa", ""), dados.get("chassi", ""),
        dados.get("ano_fab_modelo", ""), dados.get("tipo_documento", ""),
        arquivo, texto
    ))

    conn.commit()
    cur.close()
    conn.close()


def listar_lotes():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tabela_lotes ORDER BY id DESC")
    r = cur.fetchall()
    cur.close()
    conn.close()
    return r


def listar_registros():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tabela_registros ORDER BY id DESC")
    r = cur.fetchall()
    cur.close()
    conn.close()
    return r
