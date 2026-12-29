"""Julga as respostas de uma suíte: python3 scripts/julgar.py ajuste-combinacoes ajuste

Vão ao juiz a frase do modelo e a regra que o atendente lê. Quem mandou para a supervisão não afirmou nada sobre a empresa.
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from src.bateria import ler_jsonl  # noqa: E402
from src.juiz import julgar_todos  # noqa: E402
from src.metricas import bruta  # noqa: E402
from src.saida import finalizar  # noqa: E402

rodada, suite = sys.argv[1], sys.argv[2]
itens = {i["id"]: i for i in json.loads((RAIZ / f"dados/{suite}.json").read_text(encoding="utf-8"))}
pares = []
for r in ler_jsonl(RAIZ / f"resultados/colab/{rodada}.jsonl"):
    i = itens[r["id"]]
    lidas = [bruta(i, r["texto"], r["com_base"])] + ([finalizar(r["texto"], i["pergunta"], i["base"])] if r["com_base"] else [])
    pares += [(i, l["texto"]) for l in lidas if not l["encaminhou"]]
sufixo = f"-{sys.argv[3]}" if len(sys.argv) > 3 else ""  # uma segunda passada do juiz, para medir a variação dele
v = julgar_todos(pares, RAIZ / f"resultados/vereditos-{rodada}{sufixo}.jsonl")
print(f"{len(pares)} textos, {len(v)} vereditos diferentes, {sum(bool(x['problemas']) for x in v.values())} com problema")
