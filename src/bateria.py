"""Roda uma suíte e grava cada resposta assim que ela sai: se a sessão do Colab cair, a próxima execução continua de onde parou."""
import hashlib
import json
import os
from pathlib import Path

from .metricas import acerto_por_codigo
from .prompt import INICIO, mensagens
from .saida import finalizar


def ler_jsonl(arquivo: Path) -> list[dict]:
    return [json.loads(l) for l in arquivo.read_text(encoding="utf-8").splitlines()] if arquivo.exists() else []


def rodar(itens: list[dict], combinacao: str, gerar, prompt: str, com_base: bool, arquivo: Path, adaptador: str = "nenhum") -> list[dict]:
    """`gerar(mensagens)` devolve texto, tokens_entrada, tokens_saida e segundos. Uma execução por pergunta: a geração é determinística.

    A chave leva o adaptador e o texto exato enviado: resposta de outro treino ou de outro prompt nunca é reaproveitada.
    """
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    feitas = {r["chave"]: r for r in ler_jsonl(arquivo)}
    saida = []
    for item in itens:
        msgs = mensagens(item["pergunta"], prompt, item["base"], com_base)
        chave = f"{combinacao}|{adaptador}|{item['id']}|{hashlib.sha256(json.dumps([msgs, INICIO]).encode()).hexdigest()[:8]}"
        if chave not in feitas:
            feitas[chave] = {"chave": chave, "combinacao": combinacao, "adaptador": adaptador, "prompt": prompt, "com_base": com_base, "id": item["id"], **gerar(msgs)}
            with arquivo.open("a", encoding="utf-8") as f:
                f.write(json.dumps(feitas[chave], ensure_ascii=False) + "\n")
                f.flush()
                os.fsync(f.fileno())
        saida.append(feitas[chave])
    return saida


def placar(itens: list[dict], respostas: list[dict]) -> int:
    """Acertos que o código sabe conferir sozinho. Usado só para escolher prompt e treino na suíte de ajuste."""
    por_id = {i["id"]: i for i in itens}
    return sum(acerto_por_codigo(por_id[r["id"]], finalizar(r["texto"], por_id[r["id"]]["pergunta"], por_id[r["id"]]["base"])) for r in respostas)
