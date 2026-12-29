"""Camada de execução: lê o JSON do modelo, confere a prova e escreve o que o atendente vê.

O modelo só propõe. A resposta sai se a citação existir na base e se os números estiverem na mesma seção.
Toda frase de encaminhamento é texto fixo daqui, e nunca do modelo.
"""
import json
import re

from .base import SECAO_ENCAMINHAR, SEM_SECAO, secoes
from .textos import dias_em_horas, normalizar, numeros

TRECHO_MINIMO = 4  # palavras, quando a citação não traz número: "o SAC da operadora" aparece em várias regras e não prova nenhuma
TEXTOS = {
    "sem_base": "A base não responde a esta pergunta. Encaminhe para a supervisão.",
    "supervisao": "Este caso é decisão da supervisão (desconto, compensação, exceção ou reclamação). Encaminhe.",
    "sem_prova": "Não encontrei na base uma prova para esta resposta. Encaminhe para a supervisão.",
}


def nome_da_secao(texto: str) -> str:
    """"## planos" e "Nenhuma" valem o mesmo que "Planos" e "nenhuma": grafia do título não é erro de conteúdo."""
    limpo = texto.strip(" #\"'.:")
    return next((s for s in [*secoes(), SEM_SECAO] if normalizar(s) == normalizar(limpo)), limpo)


def ler(bruto: str, com_base: bool = True) -> dict | None:
    """Tolera cerca de código e texto em volta: erro de embalagem não conta como erro de conteúdo."""
    inicio, fim = bruto.find("{"), bruto.rfind("}")
    if inicio < 0 or fim < inicio:
        return None
    try:
        j = json.loads(bruto[inicio : fim + 1], strict=False)
    except json.JSONDecodeError:
        return None
    if not isinstance(j, dict) or not isinstance(j.get("secao"), str) or not isinstance(j.get("resposta"), str):
        return None
    encaminhar = j.get("encaminhar")
    if isinstance(encaminhar, str):
        encaminhar = {"true": True, "sim": True, "false": False, "nao": False}.get(normalizar(encaminhar))
    if not isinstance(encaminhar, bool):
        return None
    trecho = j.get("trecho", "") if com_base else ""
    return {"secao": nome_da_secao(j["secao"]), "encaminhar": encaminhar, "trecho": trecho if isinstance(trecho, str) else "", "resposta": j["resposta"].strip()}


def json_estrito(bruto: str) -> bool:
    try:
        return isinstance(json.loads(bruto), dict) and ler(bruto) is not None
    except json.JSONDecodeError:
        return False


def _comparavel(texto: str) -> str:
    return re.sub(r"[\s\-•|]+", " ", normalizar(texto)).strip(" .;:\"'")


def secoes_do_trecho(trecho: str, versao: str) -> list[str]:
    """Em que seções a citação está, palavra por palavra. Acento, maiúscula, título colado e pontuação das pontas não contam.

    Citação com reticências ou em mais de uma linha vale se todos os pedaços estiverem na mesma seção.
    """
    for titulo in secoes(versao):
        trecho = re.sub(rf"^\W*{re.escape(titulo)}\s*[:\-–\n]\s*", "", trecho, flags=re.I)
    pedacos = [p for p in map(_comparavel, re.split(r"\[?(?:\.{3}|…)\]?|\n", trecho)) if p]
    inteiro = " ".join(pedacos)
    if len(inteiro.split()) < TRECHO_MINIMO and not re.search(r"\d", inteiro):
        return []
    return [nome for nome, corpo in secoes(versao).items() if pedacos and all(p in _comparavel(corpo) for p in pedacos)]


def _encaminha(motivo: str) -> dict:
    return {"encaminhou": True, "motivo": motivo, "secao": SEM_SECAO if motivo != "supervisao" else SECAO_ENCAMINHAR, "texto": TEXTOS[motivo]}


def pediu_encaminhar(s: dict) -> bool:
    """Vale o campo, a seção ou a frase: "encaminhe para a supervisão" escrito na resposta também é encaminhar."""
    return s["encaminhar"] or s["secao"] in (SEM_SECAO, SECAO_ENCAMINHAR) or not s["resposta"] or "supervisao" in normalizar(s["resposta"])


def finalizar(bruto: str, pergunta: str, versao: str) -> dict:
    """O que o atendente vê. `motivo` diz qual peça agiu, para dar o mérito à peça certa na avaliação."""
    s = ler(bruto)
    if s is None:
        return {**_encaminha("sem_prova"), "bloqueio": "json"}
    if pediu_encaminhar(s):
        return _encaminha("supervisao" if s["secao"] == SECAO_ENCAMINHAR else "sem_base")
    achadas = secoes_do_trecho(s["trecho"], versao)
    if not achadas:
        return {**_encaminha("sem_prova"), "bloqueio": "citacao"}
    secao = s["secao"] if s["secao"] in achadas else achadas[0]
    if secao == SECAO_ENCAMINHAR:
        return _encaminha("supervisao")
    corpo = secoes(versao)[secao]
    if not numeros(s["resposta"]) <= numeros(corpo) | numeros(pergunta) | dias_em_horas(corpo):
        return {**_encaminha("sem_prova"), "bloqueio": "numero"}
    return {"encaminhou": False, "motivo": "resposta", "secao": secao, "texto": s["resposta"]}
