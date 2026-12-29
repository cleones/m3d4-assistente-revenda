"""Estatística usada no relatório. Só a biblioteca padrão."""
import random
from math import comb, sqrt


def mcnemar_exato(so_a: int, so_b: int) -> float:
    """p bilateral para pares discordantes: `so_a` = só A acertou, `so_b` = só B acertou."""
    n = so_a + so_b
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(so_a, so_b) + 1)) / 2**n)


def wilson(acertos: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Intervalo de 95% de uma proporção; serve para amostra pequena e para 0% ou 100%."""
    p, d = acertos / n, 1 + z * z / n
    centro, folga = (p + z * z / (2 * n)) / d, z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, centro - folga), min(1.0, centro + folga)


def diferenca_pareada(a: list[bool], b: list[bool], reps: int = 10_000, semente: int = 42) -> tuple[float, float, float]:
    """Diferença b − a em proporção, com intervalo de 95% por bootstrap sobre as perguntas."""
    d = [int(y) - int(x) for x, y in zip(a, b, strict=True)]
    sorteio = random.Random(semente)
    medias = sorted(sum(sorteio.choices(d, k=len(d))) / len(d) for _ in range(reps))
    return sum(d) / len(d), medias[int(0.025 * reps)], medias[int(0.975 * reps) - 1]
