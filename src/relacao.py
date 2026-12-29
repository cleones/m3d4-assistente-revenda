"""Travas escritas DEPOIS da suíte reservada, para as falhas que ela mostrou. Não entram no resultado oficial.

1. Regra sem nenhuma palavra em comum com a pergunta não sai: vira encaminhamento. Fecha "o que ele faz com o roteador?" respondido com a lista de repetidores.
2. "Plano de 650 mega" é consulta de tabela: o código procura a velocidade de download, e o modelo não escolhe a linha.
"""
import re

from .base import secoes
from .saida import _encaminha
from .textos import normalizar

# Palavras que aparecem em quase toda pergunta e não dizem do que ela trata.
COMUNS = {normalizar(p) for p in """para pela pelo pelos pelas com sem que quem qual quais quando quanto quantos como onde isso esse essa este esta mais menos muito pode posso cliente
pedido atendente ela ele eles dela dele deles tem ter ser está estou uma uns umas gente antes depois ainda agora hoje fica faço fazer quer passa passar vem vai sobre certo""".split()}
VELOCIDADE = re.compile(r"(\d{2,4})\s*(?:mega|mb|mbps)\b", re.I)


def _raizes(texto: str) -> set[str]:
    """Cinco primeiras letras de cada palavra que diz o assunto: "instalar" e "instalação" contam como a mesma."""
    return {p[:5] for p in re.findall(r"[a-z0-9]+", normalizar(texto)) if (len(p) >= 4 or p.isdigit() and len(p) >= 3) and p not in COMUNS}


def tem_relacao(pergunta: str, regra: str) -> bool:
    return bool(_raizes(pergunta) & _raizes(regra))


def plano_pela_velocidade(pergunta: str, versao: str) -> tuple[str, str] | None:
    """(seção, linha) do plano com aquele download, ou None. Upload não conta: 1300/650 não é "o de 650"."""
    pedida = VELOCIDADE.search(pergunta)
    if not pedida:
        return None
    for secao, corpo in secoes(versao).items():
        for linha in corpo.splitlines():
            if re.search(rf"(?<!\d){pedida.group(1)}/\d+ Mbps", linha):
                return secao, linha.lstrip("- ").strip()
    return None


def reforcar(final: dict, pergunta: str, versao: str) -> dict:
    """Recebe o que `finalizar` devolveu."""
    if final["encaminhou"]:
        return final
    plano = plano_pela_velocidade(pergunta, versao)
    if plano:
        return {**final, "motivo": "tabela", "secao": plano[0], "texto": plano[1]}
    if not tem_relacao(pergunta, final["texto"] + " " + final["secao"]):
        return {**_encaminha("sem_prova"), "bloqueio": "relacao"}
    return final
