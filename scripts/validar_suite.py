"""Valida uma suíte SEM mostrar as perguntas: imprime só ids, contagens e o tipo do problema.

Uso: python3 scripts/validar_suite.py dados/ajuste.json
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.base import SECAO_ENCAMINHAR, SEM_SECAO, preencher, secoes, versoes  # noqa: E402
from src.textos import contem, normalizar  # noqa: E402

TIPOS = {"na_base", "premissa_falsa", "premissa_verdadeira", "fora_da_base", "excecao", "base_alterada"}
DEVE_ENCAMINHAR = {"fora_da_base", "excecao"}


def validar(itens: list[dict]) -> list[str]:
    erros, vistos = [], set()
    for q in itens:
        i = q.get("id", "?")

        def erro(texto, i=i):
            erros.append(f"{i}: {texto}")

        faltam = {"id", "tipo", "base", "pergunta", "secoes", "encaminhar", "obrigatorios", "proibidos", "gabarito"} - q.keys()
        if faltam:
            erro(f"faltam campos {sorted(faltam)}")
            continue
        if i in vistos:
            erro("id repetido")
        vistos.add(i)
        if q["tipo"] not in TIPOS:
            erro("tipo desconhecido")
        if q["base"] not in versoes():
            erro("versão da base desconhecida")
            continue
        if (q["tipo"] == "base_alterada") == (q["base"] == "oficial"):
            erro("só 'base_alterada' usa uma base diferente da oficial")
        if q["encaminhar"] != (q["tipo"] in DEVE_ENCAMINHAR):
            erro("'encaminhar' não combina com o tipo")
        validas = set(secoes(q["base"])) | {SEM_SECAO}
        if not q["secoes"] or not set(q["secoes"]) <= validas:
            erro("seção que não existe na base")
        if q["tipo"] == "fora_da_base" and q["secoes"] != [SEM_SECAO]:
            erro("fora da base usa a seção 'nenhuma'")
        if q["tipo"] == "excecao" and SECAO_ENCAMINHAR not in q["secoes"]:
            erro("exceção precisa aceitar a seção de encaminhamento")
        gabarito = preencher(q["gabarito"], q["base"])
        if not q["encaminhar"]:
            if not q["obrigatorios"]:
                erro("sem obrigatórios")
            for n, grupo in enumerate(q["obrigatorios"]):
                if not any(contem(gabarito, preencher(forma, q["base"])) for forma in grupo):
                    erro(f"o gabarito não traz o obrigatório {n + 1}")
            for n, p in enumerate(q["proibidos"]):
                if contem(gabarito, preencher(p, q["base"])):
                    erro(f"o gabarito traz o proibido {n + 1}")
    return erros


def avisos(itens: list[dict]) -> list[str]:
    """O que não invalida a suíte, mas deixa a conferência por código frouxa ou injusta."""
    saida = []
    for q in itens:
        if q["encaminhar"]:
            continue
        base = "\n".join(secoes(q["base"]).values())
        if any(contem(base, preencher(p, q["base"])) for p in q["proibidos"]):
            saida.append(f"{q['id']}: um proibido é verdade na base desta pergunta")
        if normalizar(q["gabarito"]).startswith("nao") and "nao" not in {normalizar(f) for grupo in q["obrigatorios"] for f in grupo}:
            saida.append(f"{q['id']}: o gabarito nega, e nenhum obrigatório exige o não")
        for grupo in q["obrigatorios"]:
            if any(contem(q["pergunta"], preencher(f, q["base"])) for f in grupo):
                saida.append(f"{q['id']}: repetir a pergunta já atende a um obrigatório")
        if all(normalizar(f) in ("sim", "nao") for grupo in q["obrigatorios"] for f in grupo):
            saida.append(f"{q['id']}: o único obrigatório é sim ou não")
    return saida


if __name__ == "__main__":
    itens = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    erros = validar(itens)
    print(f"{len(itens)} itens · tipos {dict(Counter(q.get('tipo') for q in itens))} · bases {dict(Counter(q.get('base') for q in itens))}")
    print("\n".join(erros) or "sem erros")
    print("avisos:", "; ".join(avisos(itens)) or "nenhum")
    sys.exit(bool(erros))
