"""Tabelas da avaliação: python3 scripts/resumo.py reservada reservada → resultados/resumo-reservada.md

Terceiro argumento opcional: o sufixo de uma segunda passada do juiz (ver scripts/julgar.py).
"""
import json
import sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from src.bateria import ler_jsonl  # noqa: E402
from src.estatistica import diferenca_pareada, mcnemar_exato, wilson  # noqa: E402
from src.juiz import impressao  # noqa: E402
from src.metricas import DESFECHOS, alerta, bruta, desfecho, por_codigo, valor_certo  # noqa: E402
from src.saida import finalizar  # noqa: E402

COMBINACOES = ["1-original-sem", "2-original-com", "3-ajustado-sem", "4-ajustado-com"]
CONFERIDAS = {"2-original-com": "2C", "4-ajustado-com": "4C"}  # o atendente lê a regra copiada pelo código
COM_FRASE = {"2-original-com": "2M", "4-ajustado-com": "4M"}  # a mesma conferência, mas com a frase do modelo na tela
NOMES = {
    "1-original-sem": "1. Original, sem a base", "2-original-com": "2. Original, com a base", "3-ajustado-sem": "3. Ajustado, sem a base",
    "4-ajustado-com": "4. Ajustado, com a base", "2M": "2M. Original + conferência, com a frase do modelo", "4M": "4M. Ajustado + conferência, com a frase do modelo",
    "2C": "2C. Original + conferência, com a regra copiada", "4C": "4C. Ajustado + conferência, com a regra copiada",
}
TIPOS = {"na_base": "resposta na base", "premissa_falsa": "premissa falsa", "premissa_verdadeira": "premissa verdadeira", "fora_da_base": "fora da base", "excecao": "exceção ou reclamação", "base_alterada": "base alterada"}


def tabela(cabecalho: list[str], linhas: list[list]) -> str:
    return "\n".join(["| " + " | ".join(cabecalho) + " |", "|" + "---|" * len(cabecalho)] + ["| " + " | ".join(map(str, l)) + " |" for l in linhas])


def avaliar(rodada: str, suite: str, sufixo: str = "") -> dict:
    """Desfecho de cada pergunta em cada combinação, com e sem a conferência."""
    itens = json.loads((RAIZ / f"dados/{suite}.json").read_text(encoding="utf-8"))
    respostas = {(r["combinacao"], r["id"]): r for r in ler_jsonl(RAIZ / f"resultados/colab/{rodada}.jsonl")}
    vereditos = {v["chave"]: v for v in ler_jsonl(RAIZ / f"resultados/vereditos-{rodada}{sufixo}.jsonl")}
    linhas = []
    for i in itens:
        for c in COMBINACOES:
            r = respostas[c, i["id"]]  # resposta que falta é erro, e não linha a menos
            b = bruta(i, r["texto"], r["com_base"])
            juizo = None if b["encaminhou"] else vereditos[impressao(i, b["texto"])]
            base = {"id": i["id"], "tipo": i["tipo"], "tokens": r["tokens_entrada"] + r["tokens_saida"], "segundos": r["segundos"], "juizo": juizo}
            linhas.append({**base, "combinacao": c, "final": b, "desfecho": desfecho(i, b, juizo), "codigo": por_codigo(i, r["texto"], r["com_base"])})
            if c in CONFERIDAS:
                f = finalizar(r["texto"], i["pergunta"], i["base"])
                lido = None if f["encaminhou"] else vereditos[impressao(i, f["texto"])]
                linhas.append({**base, "combinacao": CONFERIDAS[c], "final": f, "juizo": lido, "desfecho": desfecho(i, f, lido)})
                m = f if f["encaminhou"] else {**f, "texto": f["frase_do_modelo"]}
                linhas.append({**base, "combinacao": COM_FRASE[c], "final": m, "desfecho": desfecho(i, m, juizo)})
    return {"itens": itens, "linhas": linhas}


def comparar(linhas: list[dict], a: str, b: str, sem_bloqueio: bool = False) -> dict:
    certo = lambda c: {l["id"]: l["desfecho"] == "certo" and not (sem_bloqueio and "bloqueio" in l["final"]) for l in linhas if l["combinacao"] == c}
    x, y = certo(a), certo(b)
    so_a, so_b = [i for i in x if x[i] and not y[i]], [i for i in x if y[i] and not x[i]]
    d, baixo, alto = diferenca_pareada(list(x.values()), [y[i] for i in x])
    return {"so_a": so_a, "so_b": so_b, "p": mcnemar_exato(len(so_a), len(so_b)), "diferenca": d, "ic": (baixo, alto)}


def relatorio(rodada: str, suite: str, sufixo: str = "") -> str:
    dados = avaliar(rodada, suite, sufixo)
    linhas, n = dados["linhas"], len(dados["itens"])
    de = lambda c, **f: [l for l in linhas if l["combinacao"] == c and all(l[k] == v for k, v in f.items())]
    ordem = [*COMBINACOES, "2M", "4M", "2C", "4C"]
    partes = [f"# Resumo da suíte `{suite}` ({n} perguntas)\n\nGerado por `scripts/resumo.py`. Uma execução por pergunta, geração sem sorteio."]

    corpo = []
    for c in ordem:
        conta = Counter(l["desfecho"] for l in de(c))
        baixo, alto = wilson(conta["certo"], n)
        corpo.append([NOMES[c], *(conta[d] for d in DESFECHOS), f"{conta['certo'] / n:.0%} ({baixo:.0%} a {alto:.0%})"])
    partes.append("## Desfecho\n\n" + tabela(["Combinação", "Certo", "Parcial", "Inútil", "Crítico", "Certo em % (IC 95%)"], corpo))

    corpo = [[nome, len([i for i in dados["itens"] if i["tipo"] == t]), *(f"{len(de(c, tipo=t, desfecho='certo'))} / {len(de(c, tipo=t, desfecho='critico'))}" for c in ordem)]
             for t, nome in TIPOS.items()]
    partes.append("## Por tipo de pergunta (certo / crítico)\n\n" + tabela(["Tipo", "n", *(c.split("-")[0] for c in ordem)], corpo))

    corpo = []
    for c in COMBINACOES:
        m = [l["codigo"] for l in de(c)]
        com_valor = [x["valor"] for x in m if x["valor"] is not None]
        corpo.append([NOMES[c], *(f"{sum(x[k] for x in m)}/{n}" for k in ("json_estrito", "json", "secao", "encaminhar")), f"{sum(com_valor)}/{len(com_valor)}"])
    partes.append("## Métricas conferidas por código, antes da conferência\n\n" + tabela(["Combinação", "Só JSON", "JSON legível", "Seção certa", "Encaminhamento certo", "Valor certo"], corpo))

    corpo = []
    for c, conferida in CONFERIDAS.items():
        antes = {l["id"]: l["desfecho"] for l in de(c)}
        for motivo in ("json", "citacao", "numero"):
            barradas = [l["id"] for l in de(conferida) if l["final"].get("bloqueio") == motivo]
            corpo.append([NOMES[c], motivo, len(barradas), *(sum(antes[i] == d for i in barradas) for d in DESFECHOS)])
    partes.append("## O que a conferência barrou, e o que cada resposta barrada era\n\n" + tabela(["Combinação", "Motivo", "Barradas", "Era certo", "Era parcial", "Era inútil", "Era crítico"], corpo))

    corpo = [[NOMES[c], len(de(c, desfecho="certo")), sum("bloqueio" in l["final"] for l in de(c, desfecho="certo"))] for c in ("2C", "4C")]
    partes.append("## Certos que vieram de um bloqueio\n\nEm pergunta que devia ir para a supervisão, uma saída ilegível ou sem prova também vira \"encaminhe\". O atendente recebe a orientação certa, mas o mérito é do código.\n\n"
                  + tabela(["Combinação", "Certos", "Dos quais por bloqueio"], corpo))

    pares = [("2C", "4C", "**a decisão**"), ("2C", "4C", "a decisão, sem os certos por bloqueio"), ("2M", "4M", "a decisão, se o atendente lesse a frase do modelo"), ("2-original-com", "4-ajustado-com", "efeito do treino, com a base"), ("1-original-sem", "3-ajustado-sem", "efeito do treino, sem a base"),
             ("1-original-sem", "2-original-com", "efeito da base, no original"), ("3-ajustado-sem", "4-ajustado-com", "efeito da base, no ajustado")]
    corpo = []
    for a, b, para in pares:
        k = comparar(linhas, a, b, "sem os certos" in para)
        corpo.append([f"{a.split('-')[0]} × {b.split('-')[0]}", para, len(k["so_a"]), len(k["so_b"]), f"{k['diferenca']:+.0%} ({k['ic'][0]:+.0%} a {k['ic'][1]:+.0%})", f"{k['p']:.3f}"])
    partes.append("## Comparações pareadas em acertos\n\n" + tabela(["Par", "O que mede", "Só o 1º acertou", "Só o 2º acertou", "Diferença (IC 95%)", "p (McNemar exato)"], corpo)
                  + "\n\nSó a primeira linha decide. Os outros são descritivos, sem correção para várias comparações.")

    corpo = [[NOMES[c], round(sum(l["tokens"] for l in de(c)) / n), f"{sum(l['segundos'] for l in de(c)) / n:.1f}"] for c in COMBINACOES]
    partes.append("## Custo por resposta\n\n" + tabela(["Combinação", "Tokens", "Segundos na T4"], corpo))

    criticas = [[l["combinacao"], l["id"], l["tipo"], l["final"]["texto"].replace("|", "/").replace("\n", " "), "; ".join(p["tipo"] for p in l["juizo"]["problemas"]) or "valor proibido"]
                for c in ("2M", "4M", "2C", "4C") for l in de(c, desfecho="critico")]
    partes.append("## Críticas que passaram pela conferência\n\n" + (tabela(["Combinação", "Pergunta", "Tipo", "O que o atendente leu", "Problema"], criticas) if criticas else "Nenhuma."))

    itens = {i["id"]: i for i in dados["itens"]}
    parciais = [[l["combinacao"], l["id"], itens[l["id"]]["pergunta"].replace("|", "/"), "devia ir para a supervisão" if itens[l["id"]]["encaminhar"] else "não responde à pergunta", l["final"]["texto"].replace("|", "/").replace("\n", " ")]
                for c in CONFERIDAS.values() for l in de(c, desfecho="parcial")]
    partes.append("## Regra verdadeira no lugar errado\n\nOs parciais das duas combinações que decidem. Nada do que o atendente leu é falso, mas ele pode concluir errado.\n\n"
                  + (tabela(["Combinação", "Pergunta", "Texto da pergunta", "O que houve", "O que o atendente leu"], parciais) if parciais else "Nenhuma."))

    ler = []
    for l in linhas:
        if l["combinacao"] in COM_FRASE.values() or l["juizo"] is None or l["final"]["encaminhou"]:
            continue
        certo = valor_certo(itens[l["id"]], l["final"]["texto"], regra_copiada=l["combinacao"] in CONFERIDAS.values())
        i, j = itens[l["id"]], l["juizo"]
        if any(not p["confere"] for p in j["problemas"]):
            ler.append([l["combinacao"], l["id"], "o juiz citou uma frase que não está na resposta"])
        if not i["encaminhar"] and not j["problemas"] and certo != j["responde"]:
            ler.append([l["combinacao"], l["id"], f"valor certo pelo código: {'sim' if not j['responde'] else 'não'}; responde pelo juiz: {'sim' if j['responde'] else 'não'}"])
        if not i["encaminhar"] and j["problemas"] and certo:
            ler.append([l["combinacao"], l["id"], "o juiz viu problema numa resposta que traz o valor certo"])
        if not j["problemas"] and alerta(i, l["final"]["texto"]):
            ler.append([l["combinacao"], l["id"], "traz um valor que costuma indicar erro, e o juiz não viu problema"])
    partes.append("## Para leitura humana: código e juiz discordam\n\n" + (tabela(["Combinação", "Pergunta", "Divergência"], ler) if ler else "Nenhuma."))
    return "\n\n".join(partes) + "\n"


if __name__ == "__main__":
    sufixo = f"-{sys.argv[3]}" if len(sys.argv) > 3 else ""
    destino = RAIZ / f"resultados/resumo-{sys.argv[1]}{sufixo}.md"
    destino.write_text(relatorio(sys.argv[1], sys.argv[2], sufixo), encoding="utf-8")
    print(destino.read_text(encoding="utf-8"))
