"""Pergunta por pergunta, o que o modelo original inventou sem a base e o que mudou com ela: python3 scripts/alucinacoes.py → resultados/alucinacoes.md"""
import sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from scripts.resumo import avaliar, tabela  # noqa: E402

NOMES = {"certo": "certa", "parcial": "parcial", "inutil": "inútil", "critico": "**crítica**"}
PLURAL = {"certo": ("certa", "certas"), "parcial": ("parcial", "parciais"), "inutil": ("inútil", "inúteis"), "critico": ("crítica", "críticas")}
PROBLEMAS = {"contradiz": "contradiz a base", "sem_lastro": "inventa", "decide": "decide exceção"}
SEM, COM, CODIGO = "1-original-sem", "2-original-com", "2C"


def alucinou(linha: dict) -> bool:
    """Crítica por contradizer a base ou por não ter lastro nela. Decidir uma exceção é crítica, mas não é alucinação."""
    return linha["desfecho"] == "critico" and any(p["tipo"] != "decide" for p in linha["juizo"]["problemas"])


def relatorio() -> str:
    dados = avaliar("reservada", "reservada")
    l = {(x["combinacao"], x["id"]): x for x in dados["linhas"]}
    ids = [i["id"] for i in dados["itens"]]
    criticas = {c: [i for i in ids if l[c, i]["desfecho"] == "critico"] for c in (SEM, COM, CODIGO)}
    texto = lambda c, i: l[c, i]["final"]["texto"].replace("|", "/").replace("\n", " ") or "mandou para a supervisão"
    problema = lambda c, i: ", ".join(PROBLEMAS[t] for t in PROBLEMAS if t in {p["tipo"] for p in l[c, i]["juizo"]["problemas"]})
    resumo = [[nome, len(criticas[c]), sum(alucinou(l[c, i]) for i in ids), len(criticas[c]) - sum(alucinou(l[c, i]) for i in ids)]
              for c, nome in ((SEM, "Sem a base"), (COM, "Com a base"), (CODIGO, "Com a base e o código"))]
    contagem = lambda c: Counter(l[c, i]["desfecho"] for i in criticas[SEM])
    destino = lambda c: ", ".join(f"{contagem(c)[d]} {PLURAL[d][contagem(c)[d] > 1]}" for d in NOMES if contagem(c)[d])
    pergunta = {i["id"]: i["pergunta"].replace("|", "/") for i in dados["itens"]}
    novas = [i for i in criticas[COM] if i not in criticas[SEM]]
    corpo = [[i, pergunta[i], texto(SEM, i), problema(SEM, i), NOMES[l[COM, i]["desfecho"]], NOMES[l[CODIGO, i]["desfecho"]], texto(CODIGO, i)] for i in criticas[SEM]]
    return "\n\n".join([
        "# Alucinações do modelo original, pergunta por pergunta",
        "Gerado por `scripts/alucinacoes.py`, com as respostas e os vereditos da suíte reservada (44 perguntas). Alucinação é a resposta que contradiz a base ou que inventa o que não está nela. Decidir uma exceção também é resposta crítica, mas é outro erro.\n\nA conta sem a base é um piso: quando o modelo aponta a seção da supervisão, vale o encaminhamento, e a frase que veio junto não é julgada. Na R28, ele inventou uma meta de vendas e contou como certo.",
        tabela(["Modelo original", "Críticas", "Das quais alucinações", "Das quais só decidem exceção"], resumo),
        f"**O que aconteceu com as {len(criticas[SEM])} críticas sem a base:** com a base, {destino(COM)}. Com a base e o código, {destino(CODIGO)}.",
        f"**Críticas que só apareceram com a base:** {', '.join(novas)}. O modelo citou a base e escreveu uma frase errada; com a regra copiada pelo código, nenhuma continua crítica.",
        f"## As {len(criticas[SEM])} perguntas\n\n" + tabela(["Pergunta", "Texto", "Sem a base, o modelo respondeu", "Problema", "Com a base", "Com a base e o código", "O que o atendente lê"], corpo),
        "## As que apareceram com a base\n\n" + tabela(["Pergunta", "Texto", "Com a base, o modelo respondeu", "Problema", "Com a base e o código"], [[i, pergunta[i], texto(COM, i), problema(COM, i), NOMES[l[CODIGO, i]["desfecho"]]] for i in novas]),
    ]) + "\n"


if __name__ == "__main__":
    destino = RAIZ / "resultados/alucinacoes.md"
    destino.write_text(relatorio(), encoding="utf-8")
    print(destino.read_text(encoding="utf-8"))
