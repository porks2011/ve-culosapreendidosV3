import os
from flask import Flask, request, jsonify
from database import init_db
from extract import ler_pdf, extrair_campos
from utils import gerar_protocolo
from models import inserir_lote, inserir_registro, listar_lotes, listar_registros

app = Flask(__name__)

# Inicializa DB ao iniciar a aplicação
init_db()


@app.route("/", methods=["GET"])
def index():
    return """
    <h1>Upload de PDFs</h1>
    <form action="/upload" method="post" enctype="multipart/form-data">
        <input type="file" name="arquivos" multiple required>
        <button type="submit">Enviar</button>
    </form>
    """


@app.route("/upload", methods=["POST"])
def upload():
    try:
        arquivos = request.files.getlist("arquivos")

        protocolo = gerar_protocolo()
        total = len(arquivos)
        ok = 0
        erro = 0
        lista = []
        ordem = 1

        for f in arquivos:
            nome = f.filename

            if not nome.lower().endswith(".pdf"):
                lista.append({"arquivo": nome, "status": "erro"})
                erro += 1
                continue

            # Salvar em /tmp
            caminho = os.path.join("/tmp", nome)
            f.save(caminho)

            texto = ler_pdf(caminho)
            dados = extrair_campos(texto)

            inserir_registro(
                protocolo=protocolo,
                ordem=ordem,
                dados=dados,
                arquivo=nome,
                texto=texto
            )
            lista.append({"arquivo": nome, "status": "ok"})
            ok += 1
            ordem += 1

        from models import inserir_lote  # redundante, mas seguro se recarregar
        inserir_lote(
            protocolo=protocolo,
            total=total,
            ok=ok,
            erro=erro,
            lista=lista,
            obs=None
        )

        return jsonify({
            "protocolo": protocolo,
            "total": total,
            "processados_ok": ok,
            "processados_erro": erro,
            "arquivos": lista
        })

    except Exception as e:
        # Isso aparece nos logs do Render e evita 500 silencioso
        print("ERRO NO /upload:", repr(e))
        return jsonify({"erro": "falha interna", "detalhe": str(e)}), 500


@app.route("/historico", methods=["GET"])
def historico():
    return jsonify(listar_lotes())


@app.route("/tabela", methods=["GET"])
def tabela():
    registros = listar_registros()

    if not registros:
        return """
        <h1>Tabela de Registros</h1>
        <p>Não há registros cadastrados.</p>
        """

    # define as colunas que vão aparecer na tabela
    colunas = [
        "id",
        "protocolo",
        "ordem",
        "unidade1",
        "unidade2",
        "unidade3",
        "bo1",
        "bo2",
        "natureza1",
        "tipo_veiculo",
        "placa",
        "chassi",
        "ano_fab_modelo",
        "tipo_documento",
        "arquivo",
    ]

    # monta cabeçalho
    html = "<h1>Tabela de Registros</h1>"
    html += "<table border='1' cellspacing='0' cellpadding='4'>"
    html += "<tr>"
    for c in colunas:
        html += f"<th>{c}</th>"
    html += "</tr>"

    # monta linhas
    for reg in registros:
        html += "<tr>"
        for c in colunas:
            valor = reg.get(c, "")
            # evita quebrar a tabela com textos gigantes (natureza, etc.)
            if isinstance(valor, str) and len(valor) > 200:
                valor = valor[:200] + "..."
            html += f"<td>{valor}</td>"
        html += "</tr>"

    html += "</table>"
    return html



if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

