"""Julga as respostas de uma suíte: python3 scripts/julgar.py ajuste-combinacoes ajuste

Só vai ao juiz o que o modelo respondeu. Quem mandou para a supervisão não afirmou nada sobre a empresa.
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from src.bateria import ler_jsonl  # noqa: E402
from src.juiz import julgar_todos  # noqa: E402
from src.metricas import bruta  # noqa: E402

rodada, suite = sys.argv[1], sys.argv[2]
itens = {i["id"]: i for i in json.loads((RAIZ / f"dados/{suite}.json").read_text(encoding="utf-8"))}
pares = []
for r in ler_jsonl(RAIZ / f"resultados/colab/{rodada}.jsonl"):
    b = bruta(itens[r["id"]], r["texto"], r["com_base"])
    if not b["encaminhou"]:
        pares.append((itens[r["id"]], b["texto"]))
sufixo = f"-{sys.argv[3]}" if len(sys.argv) > 3 else ""  # uma segunda passada do juiz, para medir a variação dele
v = julgar_todos(pares, RAIZ / f"resultados/vereditos-{rodada}{sufixo}.jsonl")
print(f"{len(pares)} respostas, {len(v)} vereditos diferentes, {sum(bool(x['problemas']) for x in v.values())} com problema")
