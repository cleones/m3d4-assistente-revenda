"""O juiz escolheria o mesmo prompt e o mesmo treino? python3 scripts/ordem_ajuste.py → resultados/ordem-ajuste.md

Rodar depois de `python3 scripts/julgar.py ajuste ajuste`. É só conferência: a escolha foi feita pelos acertos do código, como diz o pré-registro.
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from scripts.resumo import tabela  # noqa: E402
from src.bateria import ler_jsonl, placar  # noqa: E402
from src.juiz import impressao  # noqa: E402
from src.metricas import bruta, desfecho  # noqa: E402
from src.saida import finalizar  # noqa: E402


def candidatos(itens: list[dict], respostas: list[dict], vereditos: dict) -> list[list]:
    """Uma linha por candidato, já com a conferência: acertos pelo código, certas e críticas pelo juiz."""
    grupos = {}
    for r in respostas:
        grupos.setdefault((r["combinacao"], r["prompt"], r["adaptador"]), []).append(r)
    por_id, linhas = {i["id"]: i for i in itens}, []
    for (combinacao, prompt, _), rs in grupos.items():
        fins = []
        for r in rs:
            i, b = por_id[r["id"]], bruta(por_id[r["id"]], r["texto"], r["com_base"])
            juizo = None if b["encaminhou"] else vereditos[impressao(i, b["texto"])]
            fins.append(desfecho(i, finalizar(r["texto"], i["pergunta"], i["base"]), juizo))
        linhas.append([combinacao, prompt, f"{placar(itens, rs)}/{len(rs)}", f"{fins.count('certo')}/{len(rs)}", fins.count("critico")])
    return linhas


if __name__ == "__main__":
    itens = json.loads((RAIZ / "dados/ajuste.json").read_text(encoding="utf-8"))
    vereditos = {v["chave"]: v for v in ler_jsonl(RAIZ / "resultados/vereditos-ajuste.jsonl")}
    linhas = candidatos(itens, ler_jsonl(RAIZ / "resultados/colab/ajuste.jsonl"), vereditos)
    texto = "# Escolhas na suíte de ajuste: código e juiz\n\n" + tabela(["Candidato", "Prompt", "Acertos pelo código (escolhe)", "Certas pelo juiz", "Críticas"], linhas) + "\n"
    (RAIZ / "resultados/ordem-ajuste.md").write_text(texto, encoding="utf-8")
    print(texto)
