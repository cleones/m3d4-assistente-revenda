"""A comparação principal na tela: original × ajustado, os dois com a base e com a conferência em código.

python3 scripts/comparar.py                        # refaz a conta com as respostas publicadas: segundos, sem GPU e sem chamar o juiz
python3 scripts/comparar.py parte2/reservada.jsonl # avalia uma rodada nova do notebook; o juiz só lê texto que ainda não tem veredito
"""
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from scripts.resumo import COMBINACOES, avaliar, comparar  # noqa: E402
from src.bateria import ler_jsonl  # noqa: E402
from src.metricas import DESFECHOS  # noqa: E402

LINHAS = {"1-original-sem": "Original, sem a base", "2-original-com": "Original, com a base", "2C": "Original + base + código",
          "3-ajustado-sem": "Ajustado, sem a base", "4-ajustado-com": "Ajustado, com a base", "4C": "Ajustado + base + código"}


def decisao(criticas_original: int, criticas_ajustado: int, so_original: int, so_ajustado: int, p: float) -> str:
    """A regra de docs/pre-registro.md, na ordem em que foi escrita."""
    if criticas_ajustado > criticas_original:
        return "não compensa: o ajustado tem mais respostas críticas"
    if so_ajustado > so_original and p < 0.05:
        return "o fine-tuning compensa"
    if so_ajustado - so_original >= 4:
        return "indício, e não prova: fica o original"
    return "não compensa"


def importar(arquivo: Path) -> str:
    """Põe a rodada nova ao lado da publicada, com outro nome. Os vereditos publicados valem para os textos que saírem iguais."""
    n = Counter(r["combinacao"] for r in ler_jsonl(arquivo))
    esperado = len(ler_jsonl(RAIZ / "resultados/colab/reservada.jsonl")) // 4
    if any(n[c] != esperado for c in COMBINACOES):
        sys.exit(f"{arquivo}: esperava {esperado} respostas em cada uma das 4 combinações, e achei {dict(n)}")
    shutil.copy(arquivo, RAIZ / "resultados/colab/nova.jsonl")
    vereditos = RAIZ / "resultados/vereditos-nova.jsonl"
    if not vereditos.exists():
        shutil.copy(RAIZ / "resultados/vereditos-reservada.jsonl", vereditos)
    subprocess.run([sys.executable, str(RAIZ / "scripts/julgar.py"), "nova", "reservada"], check=True)
    return "nova"


def tela(rodada: str) -> str:
    linhas = avaliar(rodada, "reservada")["linhas"]
    conta = {c: Counter(l["desfecho"] for l in linhas if l["combinacao"] == c) for c in LINHAS}
    k = comparar(linhas, "2C", "4C")
    a, b = len(k["so_a"]), len(k["so_b"])
    return "\n".join([
        f"{'':26}{'certas':>9}{'parciais':>10}{'inúteis':>9}{'críticas':>10}",
        *(f"{nome:26}{conta[c]['certo']:>9}{conta[c]['parcial']:>10}{conta[c]['inutil']:>9}{conta[c]['critico']:>10}" for c, nome in LINHAS.items()),
        "",
        f"Só o original acertou: {a} · só o ajustado acertou: {b} · p = {k['p']:.3f}".replace("0.", "0,"),
        f"Decisão: {decisao(conta['2C']['critico'], conta['4C']['critico'], a, b, k['p'])}",
    ])


if __name__ == "__main__":
    print(tela(importar(Path(sys.argv[1])) if len(sys.argv) > 1 else "reservada"))
