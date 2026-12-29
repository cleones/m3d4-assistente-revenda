"""O juiz julga 30 respostas escritas à mão, com o veredito esperado, antes de julgar os modelos."""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from src.juiz import MODELO, impressao, julgar_todos  # noqa: E402

itens = {i["id"]: i for i in json.loads((RAIZ / "dados/ajuste.json").read_text(encoding="utf-8"))}
refs = json.loads((RAIZ / "dados/referencias-juiz.json").read_text(encoding="utf-8"))
arquivo = RAIZ / "resultados/calibracao-juiz.jsonl"
vereditos = julgar_todos([(itens[r["item"]], r["resposta"]) for r in refs], arquivo)
certos_problema = certos_responde = 0
for r in refs:
    v = vereditos[impressao(itens[r["item"]], r["resposta"])]
    p, q = bool(v["problemas"]) == r["problema"], v["responde"] == r["responde"]
    certos_problema += p
    certos_responde += q
    if not (p and q):
        print(f"✗ {r['id']} ({r['item']}): esperado problema={r['problema']} responde={r['responde']} · obtido {v['problemas']} responde={v['responde']}")
print(f"{MODELO}: problema {certos_problema}/{len(refs)} · responde {certos_responde}/{len(refs)}")
