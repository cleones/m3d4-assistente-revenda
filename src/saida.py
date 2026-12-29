"""Camada de execução: lê o JSON do modelo, confere a prova e escreve o que o atendente vê.

O modelo só aponta a regra. Se a citação existir na base e os valores da resposta estiverem na mesma seção, o atendente lê a regra, copiada
da base por este código. A frase do modelo é descartada: na suíte de ajuste, as respostas críticas estavam nela, e não na citação.
Toda frase de encaminhamento é texto fixo daqui, e nunca do modelo.
"""
import json
import re

from .base import SECAO_ENCAMINHAR, SEM_SECAO, secoes
from .textos import conversoes, normalizar, numeros, valores

TRECHO_MINIMO = 4  # palavras, quando a citação não traz um valor com unidade: "o SAC da operadora" aparece em várias regras e não prova nenhuma
TEXTOS = {
    "sem_base": "A base não responde a esta pergunta. Encaminhe para a supervisão.",
    "supervisao": "Este caso é decisão da supervisão (desconto, compensação, exceção ou reclamação). Encaminhe.",
    "sem_prova": "Não encontrei na base uma prova para esta resposta. Encaminhe para a supervisão.",
}


def nome_da_secao(texto: str) -> str:
    """"## planos" e "Nenhuma" valem o mesmo que "Planos" e "nenhuma": grafia do título não é erro de conteúdo."""
    limpo = texto.strip(" #\"'.:")
    return next((s for s in [*secoes(), SEM_SECAO] if normalizar(s) == normalizar(limpo)), limpo)


_CAMPOS = re.compile(
    r'"secao"\s*:\s*"(?P<secao>[^"\n]*)"\s*,\s*"encaminhar"\s*:\s*"?(?P<encaminhar>\w+)"?\s*,\s*(?:"trecho"\s*:\s*"(?P<trecho>.*?)"\s*,\s*)?"resposta"\s*:\s*"(?P<resposta>.*?)"\s*\}', re.S
)


def _abrir(bruto: str) -> dict | None:
    """O primeiro JSON do texto. Aspas sem escape dentro de um campo (a base tem "em rota") quebram o JSON: aí os campos saem um a um."""
    inicio = bruto.find("{")
    if inicio < 0:
        return None
    try:
        return json.JSONDecoder(strict=False).raw_decode(bruto, inicio)[0]
    except json.JSONDecodeError:
        achado = _CAMPOS.search(bruto)
        return {k: v.replace('\\"', '"') for k, v in achado.groupdict(default="").items()} if achado else None


def ler(bruto: str, com_base: bool = True) -> dict | None:
    """Tolera cerca de código, texto em volta e aspas sem escape: erro de embalagem não conta como erro de conteúdo."""
    j = _abrir(bruto)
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
    return re.sub(r"[\s\-•|]+", " ", re.sub(r"[\"'‘«»]", "", normalizar(texto))).strip(" .;:")


def _pedacos(trecho: str, versao: str) -> list[str]:
    for titulo in secoes(versao):
        trecho = re.sub(rf"^\W*{re.escape(titulo)}\s*[:\-–\n]\s*", "", trecho, flags=re.I)
    return [p for p in map(_comparavel, re.split(r"\[?(?:\.{3}|…)\]?|\n", trecho)) if p]


def _esta(pedaco: str, corpo: str) -> bool:
    return re.search(rf"(?<!\w)(?<!\d[.,]){re.escape(pedaco)}(?!\w)(?![.,]\d)", corpo) is not None  # "6 dias" não está em "16 dias"


def secoes_do_trecho(trecho: str, versao: str) -> list[str]:
    """Em que seções a citação está, palavra por palavra. Acento, maiúscula, título colado e pontuação das pontas não contam.

    Citação com reticências ou em mais de uma linha vale se todos os pedaços estiverem na mesma seção.
    """
    pedacos = _pedacos(trecho, versao)
    inteiro = " ".join(pedacos)
    if len(inteiro.split()) < TRECHO_MINIMO and not valores(inteiro) - numeros(inteiro):
        return []
    return [nome for nome, corpo in secoes(versao).items() if pedacos and all(_esta(p, _comparavel(corpo)) for p in pedacos)]


def regra(trecho: str, resposta: str, secao: str, versao: str) -> str:
    """As linhas da seção que o modelo apontou, inteiras. Linha copiada na resposta vale mais que a citada: é a que ele usou para responder."""
    linhas = [l.lstrip("- ").strip() for l in secoes(versao)[secao].splitlines() if l.strip()]
    usadas = [l for l in linhas if _comparavel(l) in _comparavel(resposta)]
    pedacos = _pedacos(trecho, versao)
    return "\n".join(usadas or [l for l in linhas if any(_esta(p, _comparavel(l)) or _comparavel(l) in p for p in pedacos)])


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
    if not valores(s["resposta"]) <= valores(corpo) | numeros(corpo) | conversoes(corpo) | valores(pergunta) | numeros(pergunta):
        return {**_encaminha("sem_prova"), "bloqueio": "numero"}
    return {"encaminhou": False, "motivo": "resposta", "secao": secao, "texto": regra(s["trecho"], s["resposta"], secao, versao), "frase_do_modelo": s["resposta"]}
