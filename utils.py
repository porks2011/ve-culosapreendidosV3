from datetime import datetime


def gerar_protocolo() -> str:
    agora = datetime.now()
    return agora.strftime("%Y%m%d-%H%M%S")


def limpar_texto(txt: str) -> str:
    if not txt:
        return ""
    # simplifica quebras de linha e espaços
    t = txt.replace("\r", " ").replace("\n", " ")
    while "  " in t:
        t = t.replace("  ", " ")
    return t.strip()
