"""Efeito das travas de `src/relacao.py`, escritas depois da suíte reservada: python3 scripts/explorar_trava.py

É exploração, e não resultado: quem escreveu as travas já tinha lido as respostas. Uma suíte nova diria se o efeito se mantém.
"""
import sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from scripts.resumo import avaliar, comparar, tabela  # noqa: E402
from src.bateria import ler_jsonl  # noqa: E402
from src.juiz import impressao  # noqa: E402
from src.metricas import DESFECHOS, desfecho  # noqa: E402
from src.relacao import reforcar  # noqa: E402

partes = ["# Exploração: duas travas escritas depois da suíte reservada", __doc__.split("\n\n")[1].strip()]
for rodada, suite in (("ajuste-combinacoes", "ajuste"), ("reservada", "reservada")):
    dados = avaliar(rodada, suite)
    itens = {i["id"]: i for i in dados["itens"]}
    vereditos = {v["chave"]: v for v in ler_jsonl(RAIZ / f"resultados/vereditos-{rodada}.jsonl")}
    linhas, mudou = [l for l in dados["linhas"] if l["combinacao"] in ("2C", "4C")], []
    for l in list(linhas):
        i = itens[l["id"]]
        f = reforcar(l["final"], i["pergunta"], i["base"])
        d = desfecho(i, f, None if f["encaminhou"] else vereditos[impressao(i, f["texto"])])
        linhas.append({**l, "combinacao": l["combinacao"][0] + "T", "final": f, "desfecho": d})
        if d != l["desfecho"]:
            mudou.append([l["combinacao"], l["id"], i["pergunta"].replace("|", "/"), l["desfecho"], d])
    corpo = []
    for c in ("2C", "2T", "4C", "4T"):
        n = Counter(l["desfecho"] for l in linhas if l["combinacao"] == c)
        corpo.append([c, *(n[d] for d in DESFECHOS)])
    r = comparar(linhas, "2T", "4T")
    partes += [f"## Suíte `{suite}` ({len(itens)} perguntas)", "2T e 4T são 2C e 4C com as duas travas.", tabela(["Combinação", *DESFECHOS], corpo),
               "2T × 4T: " + ", ".join(f"{k} {v}" for k, v in r.items()), tabela(["Combinação", "Pergunta", "Texto da pergunta", "Antes", "Depois"], mudou)]
saida = "\n\n".join(partes) + "\n"
(RAIZ / "resultados/exploratorio-trava.md").write_text(saida, encoding="utf-8")
print(saida)
