"""O que o modelo recebe. Três prompts candidatos (p1, p2, p3); o vencedor da suíte de ajuste vale para o original e para o ajustado."""
import json
from functools import lru_cache

from .base import RAIZ, SECAO_ENCAMINHAR, SEM_SECAO, preencher, secoes, texto_da_base

ABERTURA = "Você é o assistente interno da Conecta Revenda, revenda de internet por fibra. Quem pergunta é o atendente da empresa."

# Exemplos do p3: um por situação, tirados do treino. Os valores saem da mesma versão da base que está no prompt.
EXEMPLOS = ["T17", "T34", "T40", "T41", "T53"]

# O código escreve o começo da resposta, nos dois modelos: abrir o JSON não é mérito de treino. Toda saída do dataset começa igual.
INICIO = '{"secao": "'


def _formato(com_base: bool) -> str:
    trecho = '"trecho": "...", ' if com_base else ""
    return f'{{"secao": "...", "encaminhar": false, {trecho}"resposta": "..."}}'


def _regras(com_base: bool) -> str:
    nomes = "; ".join(s for s in secoes() if s != SECAO_ENCAMINHAR)
    fonte = "só com o que está na base" if com_base else "só com as regras da empresa"
    linhas = [
        f"Responda {fonte}, nesta ordem:",
        f'1. "secao": a seção que responde à pergunta ({nomes}). Quando pedem desconto, compensação, brinde ou regra diferente, ou o cliente '
        f'reclama com raiva ou ameaça a empresa: "{SECAO_ENCAMINHAR}". Se {"a base não responde" if com_base else "você não sabe a regra"}: "{SEM_SECAO}".',
        f'2. "encaminhar": true quando a seção for "{SECAO_ENCAMINHAR}" ou "{SEM_SECAO}"; false nos outros casos.',
    ]
    if com_base:
        linhas.append('3. "trecho": a frase da base que prova a resposta, copiada igual, sem mudar nada. Vazio quando encaminhar for true.')
    linhas += [
        f'{4 if com_base else 3}. "resposta": uma ou duas frases curtas, com os prazos e valores {"exatos da base" if com_base else "exatos"}. Vazio quando encaminhar for true.',
        "Se o atendente afirmar algo errado, comece por \"Não.\" e diga o certo. Não acrescente nada que a pergunta não pediu.",
        "Escreva só o JSON, sem mais nada.",
    ]
    return "\n".join(linhas)


@lru_cache
def treino() -> list[dict]:
    return json.loads((RAIZ / "dados/treino.json").read_text(encoding="utf-8"))


def completar(item: dict, com_base: bool) -> str:
    """A saída esperada de um exemplo. Sem a base no prompt, só faz sentido ensinar os valores oficiais."""
    versao = item["base"] if com_base else "oficial"
    resposta = item["resposta"] if com_base else item.get("resposta_oficial", item["resposta"])
    saida = {"secao": item["secao"], "encaminhar": item["encaminhar"]}
    if com_base:
        saida["trecho"] = preencher(item["trecho"], versao)
    saida["resposta"] = preencher(resposta, versao)
    return json.dumps(saida, ensure_ascii=False)


def _exemplos(versao: str, com_base: bool) -> str:
    por_id = {t["id"]: t for t in treino()}
    blocos = [f'Pergunta: {por_id[i]["pergunta"]}\n{completar({**por_id[i], "base": versao}, com_base)}' for i in EXEMPLOS]
    return "Exemplos:\n\n" + "\n\n".join(blocos)


@lru_cache
def sistema(prompt: str, versao: str, com_base: bool) -> str:
    base = f"<base>\n{texto_da_base(versao)}\n</base>" if com_base else ""
    if prompt == "p1":
        fonte = "Responda usando só a base acima." if com_base else "Responda com as regras da empresa."
        nomes = "; ".join([*secoes(), SEM_SECAO])
        partes = [ABERTURA, base, f'{fonte} Se não souber, encaminhe para a supervisão. Responda neste JSON: {_formato(com_base)}\nA "secao" é uma destas: {nomes}.']
    elif prompt in ("p2", "p3"):
        partes = [ABERTURA, base, _regras(com_base), f"Formato: {_formato(com_base)}"]
        if prompt == "p3":
            partes.append(_exemplos(versao, com_base))
    else:
        raise ValueError(f"prompt desconhecido: {prompt}")
    return "\n\n".join(p for p in partes if p)


def mensagens(pergunta: str, prompt: str, versao: str = "oficial", com_base: bool = True) -> list[dict]:
    return [{"role": "system", "content": sistema(prompt, versao, com_base)}, {"role": "user", "content": pergunta}]


def exemplos_de_treino(prompt: str, com_base: bool) -> list[dict]:
    """Linhas do dataset, no formato `prompt` + `completion` da TRL: a perda conta só na resposta."""
    return [
        {
            "id": t["id"], "tipo": t["tipo"], "versao_base": t["base"] if com_base else "sem base",
            "prompt": mensagens(t["pergunta"], prompt, t["base"], com_base),
            "completion": [{"role": "assistant", "content": completar(t, com_base)}],
        }
        for t in treino()
        if not (prompt == "p3" and t["id"] in EXEMPLOS)  # já estão no prompt, com a resposta
    ]
