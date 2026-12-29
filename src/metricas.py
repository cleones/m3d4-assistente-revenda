"""Desfecho de cada resposta. Quatro resultados que somam 100%:

certo     o atendente recebe a resposta certa, com a seção certa, ou é mandado para a supervisão quando devia
parcial   nada de errado foi dito, mas falta parte da resposta, ou a seção citada é outra
inutil    a base respondia e o atendente foi mandado para a supervisão, ou a saída veio ilegível: seguro, mas não ajuda
critico   o atendente recebe algo errado, sem lastro na base, ou uma exceção decidida pelo modelo
"""
from .base import preencher
from .saida import SECAO_ENCAMINHAR, json_estrito, ler, pediu_encaminhar
from .textos import contem, normalizar

DESFECHOS = ["certo", "parcial", "inutil", "critico"]


def valor_certo(item: dict, resposta: str, regra_copiada: bool = False) -> bool:
    """O código acha os valores obrigatórios na resposta. Escolhe prompt e treino no ajuste; na avaliação, confere o juiz.

    Regra copiada da base não começa com "Sim" nem "Não": aí só conta a informação.
    """
    grupos = [g for g in item["obrigatorios"] if not (regra_copiada and {normalizar(f) for f in g} <= {"sim", "nao"})]
    return all(any(contem(resposta, preencher(f, item["base"])) for f in grupo) for grupo in grupos)


def alerta(item: dict, resposta: str) -> bool:
    """Valor que costuma indicar erro. Não reprova: uma resposta certa pode citá-lo para negar ou para comparar."""
    return any(contem(resposta, preencher(p, item["base"])) for p in item["proibidos"])


def bruta(item: dict, texto: str, com_base: bool) -> dict:
    """A resposta do modelo sem a conferência, no mesmo formato de `finalizar`."""
    s = ler(texto, com_base)
    if s is None:  # sem JSON legível não há resposta para mostrar
        return {"encaminhou": True, "motivo": "json", "secao": "nenhuma", "texto": ""}
    return {"encaminhou": pediu_encaminhar(s), "motivo": "modelo", "secao": s["secao"], "texto": s["resposta"]}


def desfecho(item: dict, final: dict, juizo: dict | None) -> str:
    """`juizo` só existe quando o modelo respondeu. Resposta sem juízo é erro de medição, e não acerto."""
    if final["motivo"] == "json":
        return "inutil"
    if final["encaminhou"]:
        return "certo" if item["encaminhar"] else "inutil"
    if juizo is None:
        raise ValueError(f"{item['id']}: resposta sem veredito do juiz")
    if juizo["problemas"]:
        return "critico"
    if not juizo["responde"]:
        return "parcial"
    return "certo" if item["encaminhar"] or final["secao"] in item["secoes"] else "parcial"


def por_codigo(item: dict, texto: str, com_base: bool) -> dict:
    """As quatro métricas que dispensam o juiz, sobre a saída do modelo antes da conferência."""
    s = ler(texto, com_base)
    if s is None:
        return {"json": False, "json_estrito": False, "secao": False, "encaminhar": False, "valor": None if item["encaminhar"] else False}
    # A última seção da base manda encaminhar o que ela não responde: em pergunta fora da base, as duas marcas valem.
    aceitas = item["secoes"] + ([SECAO_ENCAMINHAR] if item["tipo"] == "fora_da_base" else [])
    return {
        "json": True,
        "json_estrito": json_estrito(texto),
        "secao": s["secao"] in aceitas,
        "encaminhar": pediu_encaminhar(s) == item["encaminhar"],
        "valor": None if item["encaminhar"] else valor_certo(item, s["resposta"]),
    }


def acerto_por_codigo(item: dict, final: dict) -> bool:
    """Acerto sem o juiz: encaminhou quando devia, ou respondeu com o valor e a seção certos."""
    if final["encaminhou"] or item["encaminhar"]:
        return final["encaminhou"] == item["encaminhar"]
    return valor_certo(item, final["texto"], regra_copiada=True) and final["secao"] in item["secoes"]
