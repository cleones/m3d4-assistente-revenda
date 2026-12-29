"""Quantas perguntas seriam precisas para confirmar a diferença observada: python3 scripts/poder.py

Sorteia suítes supondo que as proporções medidas (5 e 14 pares discordantes em 44) são as verdadeiras, e conta em quantas o McNemar exato dá p < 0,05.
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.estatistica import mcnemar_exato  # noqa: E402

SO_ORIGINAL, SO_AJUSTADO, PERGUNTAS, SORTEIOS = 5 / 44, 14 / 44, (44, 60, 80, 90, 100, 120), 4000
random.seed(7)
for n in PERGUNTAS:
    confirmou = 0
    for _ in range(SORTEIOS):
        sorteios = [random.random() for _ in range(n)]
        a = sum(x < SO_ORIGINAL for x in sorteios)
        b = sum(SO_ORIGINAL <= x < SO_ORIGINAL + SO_AJUSTADO for x in sorteios)
        confirmou += b > a and mcnemar_exato(a, b) < 0.05
    print(f"{n} perguntas: {confirmou / SORTEIOS:.0%}")
