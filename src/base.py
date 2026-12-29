"""Monta a base de conhecimento em uma versão de valores (oficial, de treino, de ajuste ou reservada).

O texto é um só (dados/base/modelo.md); o que muda entre as versões são prazos, preços e algumas regras.
É o que permite conferir se o modelo segue a base que recebeu ou o que decorou no treino.
"""
import json
import re
from functools import lru_cache
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CAMPO = re.compile(r"\{\{(\w+)(?::([^:}]+):(\w+))?\}\}")
COLUNAS_PLANO = {"velocidade": 1, "pix": 2, "boleto": 3}


@lru_cache
def versoes() -> dict:
    todas = json.loads((RAIZ / "dados/base/versoes.json").read_text(encoding="utf-8"))
    reservada = RAIZ / "dados/base/versao-reservada.json"
    if reservada.exists():
        todas["reservada"] = json.loads(reservada.read_text(encoding="utf-8"))
    return todas


def _linhas_dos_planos(planos: list) -> str:
    return "\n".join(f"- {nome}: {vel}, {pix} no Pix automático ou {bol} no boleto." for nome, vel, pix, bol in planos)


def preencher(texto: str, versao: str) -> str:
    """Troca {{campo}} e {{plano:Fibra Lar:pix}} pelos valores da versão."""
    valores = versoes()[versao]

    def trocar(m: re.Match) -> str:
        campo, nome, coluna = m.groups()
        if campo == "plano":
            linha = next(p for p in valores["planos"] if p[0].startswith(nome))
            return linha[COLUNAS_PLANO[coluna]]
        if campo == "planos":
            return _linhas_dos_planos(valores["planos"])
        return valores[campo]

    return CAMPO.sub(trocar, texto)


@lru_cache
def texto_da_base(versao: str = "oficial") -> str:
    return preencher((RAIZ / "dados/base/modelo.md").read_text(encoding="utf-8").strip(), versao)


@lru_cache
def secoes(versao: str = "oficial") -> dict[str, str]:
    partes = re.split(r"^## (.+)$", texto_da_base(versao), flags=re.M)[1:]
    return {titulo.strip(): corpo.strip() for titulo, corpo in zip(partes[::2], partes[1::2])}


SECAO_ENCAMINHAR = "O que vai para a supervisão"
SEM_SECAO = "nenhuma"
