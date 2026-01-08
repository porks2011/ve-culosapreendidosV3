import re
import pdfplumber
from utils import limpar_texto

PLACA_REGEX = r"\b[A-Z]{3}-?\d[A-Z0-9]\d{2}\b"


def ler_pdf(caminho: str) -> str:
    """Lê o PDF inteiro e devolve o texto bruto."""
    texto_completo = ""
    with pdfplumber.open(caminho) as pdf:
        for p in pdf.pages:
            txt = p.extract_text() or ""
            texto_completo += "\n" + txt
    return texto_completo


def extrair_campos(texto: str) -> dict:
    """
    Decide se é Dossiê ou RDO/BO e chama o extrator específico.
    """
    raw = texto.upper()              # com quebras de linha
    flat = limpar_texto(raw)         # "achatado" numa linha só

    if "DOSSIÊ DO VEÍCULO" in raw or "DOSSIÊ DO VEICULO" in raw:
        return _extrair_dossie(raw, flat)
    else:
        return _extrair_rdo(raw, flat)


# ----------------------------------------------------------
# DOSSIE DO VEÍCULO
# ----------------------------------------------------------


def _extrair_dossie(raw: str, flat: str) -> dict:
    # Placa
    placa = ""
    m = re.search(PLACA_REGEX, flat)
    if m:
        placa = m.group(0)

    # Chassi (VIN 17 caracteres)
    chassi = ""
    m = re.search(r"\b[A-HJ-NPR-Z0-9]{17}\b", flat)
    if m:
        chassi = m.group(0)

    # Ano fabricação/modelo
    ano_fab_modelo = ""
    m = re.search(r"ANO DE FABRICA[ÇC][AÃ]O/MODELO\s+(\d{4})/(\d{4})", flat)
    if m:
        ano_fab_modelo = f"{m.group(1)}/{m.group(2)}"

    # Tipo de veículo
    tipo_veiculo = ""
    m = re.search(r"TIPO DE VE[IÍ]CULO\s+([A-ZÇÃÕÂÊÎÔÛ]+)", flat)
    if m:
        tipo_veiculo = m.group(1)

    # Unidade1: delegacia do cabeçalho
    unidade1 = ""
    m = re.search(r"(\d{1,3}º?\s*D\.P\.[^\n]+)\s*DOSSIÊ DO VE[IÍ]CULO", raw)
    if m:
        unidade1 = m.group(1).strip()
    else:
        m_all = re.findall(r"\d{1,3}º?\s*D\.P\.[^\n]+", raw)
        if m_all:
            unidade1 = m_all[0].strip()

    unidade2 = ""
    unidade3 = ""

    # Ocorrências relacionadas ao veículo
    bo1 = ""
    bo2 = ""
    natureza1 = ""
    natureza2 = ""
    natureza3 = ""

    pos = raw.find("OCORRÊNCIAS RELACIONADAS AO VEÍCULO")
    if pos == -1:
        pos = raw.find("OCORRENCIAS RELACIONADAS AO VEICULO")
    if pos != -1:
        fim = raw.find("HISTÓRICO", pos)
        bloco = raw[pos : fim if fim != -1 else None]

        m = re.search(
            r"(\d{1,3}º?\s*D\.P\.[^\n]+)\s+(\d+\/\d{4})\s+([A-ZÁ-ÚÇÃÕÂÊÎÔÛ \/]+)",
            limpar_texto(bloco),
        )
        if m:
            unidade2 = m.group(1).strip()
            bo1 = m.group(2).strip()
            natureza1 = m.group(3).strip()

    return {
        "unidade1": unidade1,
        "unidade2": unidade2,
        "unidade3": unidade3,
        "bo1": bo1,
        "bo2": bo1,
        "natureza1": natureza1,
        "natureza2": natureza2,
        "natureza3": natureza3,
        "tipo_veiculo": tipo_veiculo,
        "placa": placa,
        "chassi": chassi,
        "ano_fab_modelo": ano_fab_modelo,
        "tipo_documento": "Dossiê",
    }


# ----------------------------------------------------------
# RDO / B.O. (inclui Delegacia Eletrônica)
# ----------------------------------------------------------


def _extrair_rdo(raw: str, flat: str) -> dict:
    # ----------------- UNIDADES -----------------
    unidade1 = ""
    unidade2 = ""
    unidade3 = ""

    # Dependência (DEL.SEC., D.P. ou Delegacia Eletrônica)
    idx = raw.find("DEPENDÊNCIA:")
    if idx == -1:
        idx = raw.find("DEPENDENCIA:")
    if idx != -1:
        trecho = raw[idx : idx + 200]

        # 1) D.P.
        m = re.search(r"(\d{1,3}º?\s*D\.P\.[^\n]+)", trecho)
        if m:
            unidade1 = m.group(1)
        else:
            # 2) DEL.SEC.
            m = re.search(r"(DEL\.SEC\.[^\n]+)", trecho)
            if m:
                unidade1 = m.group(1)
            else:
                # 3) Delegacia eletrônica explícita
                if "DELEGACIA ELETRONICA" in trecho:
                    unidade1 = "DELEGACIA ELETRONICA"

        # limpar “FOLHA”, “INICIADO”, etc.
        for marker in ["FOLHA", "INICIADO", "INICIADO:", "2ª VIA", "2A VIA"]:
            posm = unidade1.find(marker)
            if posm != -1:
                unidade1 = unidade1[:posm]
        unidade1 = unidade1.strip(" -")

    # Circunscrição → unidade2
    m = re.search(r"CIRCUNSCRI[ÇC][AÃ]O:\s*(.+)", raw)
    if m:
        line = m.group(1).splitlines()[0].strip()
        for marker in [
            " LOCAL DO FATO",
            " LOCAL:",
            " - LOCAL",
            " TIPO DE LOCAL",
            " DADOS DA OCORR",
            " OCORRÊNCIA",
        ]:
            posm = line.find(marker)
            if posm != -1:
                line = line[:posm]
                break
        unidade2 = line.strip(" -")

    # unidade3 reservado (se precisar depois)
    unidade3 = ""

    # ----------------- BO -----------------
    bo1 = ""
    bo2 = ""
    m = re.search(r"BOLETIM N[ºO]\.?:\s*([A-Z0-9\-]+\/\d{4})", raw)
    if m:
        bo1 = m.group(1).strip()
        bo2 = bo1

    # ----------------- NATUREZAS -----------------
    natureza1 = ""
    natureza2 = ""
    natureza3 = ""

    # 1ª forma: bloco "Natureza(s): Espécie / Natureza"
    pos_n = raw.find("NATUREZA(S):")
    if pos_n != -1:
        bloco = raw[pos_n : pos_n + 400]
        m2 = re.search(r"ESP[ÉE]CIE:\s*([A-ZÁ-ÚÇÃÕÂÊÎÔÛ \/]+)", bloco)
        if m2:
            natureza2 = m2.group(1).strip()
        m3 = re.search(r"NATUREZA:\s*([A-ZÁ-ÚÇÃÕÂÊÎÔÛ \/]+)", bloco)
        if m3:
            natureza1 = m3.group(1).strip()
    else:
        # 2ª forma: bloco "NATUREZAS DA OCORRÊNCIA" (não criminal - localização...)
        idx2 = raw.find("NATUREZAS DA OCORRÊNCIA")
        if idx2 == -1:
            idx2 = raw.find("NATUREZAS DA OCORRENCIA")
        if idx2 != -1:
            fim = raw.find("DADOS DA OCORRÊNCIA", idx2)
            if fim == -1:
                fim = raw.find("DADOS DA OCORRENCIA", idx2)
            bloco = raw[idx2 : fim if fim != -1 else None]
            linhas = [l.strip() for l in bloco.splitlines() if l.strip()]
            linhas_nc = [l for l in linhas if "CRIMINAL" in l]
            if len(linhas_nc) >= 1:
                natureza1 = linhas_nc[0]
            if len(linhas_nc) >= 2:
                natureza2 = linhas_nc[1]

    # ----------------- VEÍCULOS -----------------
    bloco_veic_raw = raw
    start = raw.find("VEÍCULOS")
    if start == -1:
        start = raw.find("VEICULOS")
    if start != -1:
        bloco_veic_raw = raw[start : start + 1200]
    bloco_veic = limpar_texto(bloco_veic_raw)

    # Placa (primeiro veículo listado)
    placa = ""
    m = re.search(PLACA_REGEX, bloco_veic)
    if m:
        placa = m.group(0)

    # Chassi
    chassi = ""
    m = re.search(r"CHASSI[S]?:\s*([A-HJ-NPR-Z0-9]{5,25})", bloco_veic)
    if m:
        chassi = m.group(1)

    # Ano fabricação / ano modelo
    ano_fab_modelo = ""
    m = re.search(
        r"ANO FABRICA[ÇC][AÃ]O:\s*(\d{4}).{0,80}?ANO MODELO:\s*(\d{1,4})",
        bloco_veic,
    )
    if m:
        ano_fab_modelo = f"{m.group(1)}/{m.group(2)}"

    # Tipo de veículo
    tipo_veiculo = ""
    m = re.search(r"TIPO:\s*([A-ZÇÃÕÂÊÎÔÛ]+)", bloco_veic)
    if m:
        tipo_veiculo = m.group(1)

    # ----------------- TIPO DE DOCUMENTO -----------------
    tipo_documento = "Novo RDO"
    if "DELEGACIA ELETRONICA" in raw:
        tipo_documento = "B.O. ELETRÔNICO"

    return {
        "unidade1": unidade1,
        "unidade2": unidade2,
        "unidade3": unidade3,
        "bo1": bo1,
        "bo2": bo2,
        "natureza1": natureza1,
        "natureza2": natureza2,
        "natureza3": natureza3,
        "tipo_veiculo": tipo_veiculo,
        "placa": placa,
        "chassi": chassi,
        "ano_fab_modelo": ano_fab_modelo,
        "tipo_documento": tipo_documento,
    }
