"""Normalização e busca de valores no texto. Usada pela conferência, pelas métricas e pelo validador das suítes."""
import re
import unicodedata

NUMEROS = {
    "dois": 2, "duas": 2, "tres": 3, "quatro": 4, "cinco": 5, "seis": 6, "sete": 7, "oito": 8, "nove": 9, "dez": 10,
    "onze": 11, "doze": 12, "treze": 13, "quatorze": 14, "catorze": 14, "quinze": 15, "dezesseis": 16, "dezessete": 17,
    "dezoito": 18, "dezenove": 19, "vinte": 20, "trinta": 30, "quarenta": 40, "cinquenta": 50, "sessenta": 60, "setenta": 70, "oitenta": 80, "noventa": 90,
}
_DEZENAS = "|".join(n for n, v in NUMEROS.items() if v >= 20)
_UNIDADES = "|".join(["um", "uma"] + [n for n, v in NUMEROS.items() if v < 10])
_EXTENSO = rf"(?:cento e )?(?:(?:{_DEZENAS}) e (?:{_UNIDADES})|{'|'.join(NUMEROS)})"
# Só vira algarismo quando conta alguma coisa: "três dias" sim, "dois turnos" não.
_POR_EXTENSO = re.compile(rf"\b({_EXTENSO})(?= (?:dia|hora|mes|ano|semana|conta|fatura|real|reais|mega|giga))")


def _valor_por_extenso(m: re.Match) -> str:
    return str(sum({"cento": 100, "um": 1, "uma": 1, **NUMEROS}[p] for p in m.group(1).split() if p != "e"))


def normalizar(texto: str) -> str:
    """Minúsculas, sem acento nem markdown, e valores num formato só: "72h" = "setenta e duas horas" = "72 horas";
    "08h" = "08:00" = "8 horas"; "R$84.90" = "84,90 reais" = "r$ 84,90"; "dia 05" = "dia 5"."""
    t = unicodedata.normalize("NFD", texto.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = t.replace("–", "-").replace("—", "-").replace("“", '"').replace("”", '"').replace("’", "'").replace("…", "...")
    t = re.sub(r"[*_`]", "", t)
    t = re.sub(rf"(\d) \({_EXTENSO}\)", r"\1", t)  # "3 (três) dias"
    t = re.sub(rf"\b{_EXTENSO} \((\d+)\)", r"\1", t)  # "três (3) dias"
    t = _POR_EXTENSO.sub(_valor_por_extenso, t)
    t = re.sub(r"(?<![\d.,:])0+(?=\d)", "", t)
    t = re.sub(r"(?<![\d.,])(\d{1,3})\.(\d{3})(?!\d)", r"\1\2", t)  # "1.300 Mbps"
    t = re.sub(r"\bdas (\d{1,2}) as (\d{1,2})\b(?![:h\d])(?! hora)", r"das \1:00 as \2:00", t)  # "das 7 às 11"
    t = re.sub(r"\b(\d{1,2})h(\d{2})\b", r"\1:\2", t)
    t = re.sub(r"\b(\d{1,2}:\d{2}) ?h(?:s|oras)?\b", r"\1", t)
    t = re.sub(r"\b(\d{1,2}):00\b", r"\1 horas", t)
    t = re.sub(r"\b(\d{1,3}) ?(?:h|hs|hrs)\b", r"\1 horas", t)
    t = re.sub(r"(\d)(mbps|mega|giga|meses|dias|reais)\b", r"\1 \2", t)
    t = re.sub(r"(?<!\d)(\d{1,3})\.(\d{2})\b(?![.,]?\d)", r"\1,\2", t)
    t = re.sub(r"(\d),00\b", r"\1", t)
    t = re.sub(r"(?<!r\$)(?<!r\$ )(?<![\d.,])(\d+(?:[.,]\d+)*) reais\b", r"r$ \1", t)
    t = re.sub(r"r\$\s*", "r$ ", t)
    return re.sub(r"\s+", " ", t).strip()


def contem(texto: str, trecho: str) -> bool:
    """O trecho aparece inteiro: "5 dias" não casa com "15 dias", "72" não casa com "72,50", e "3 dias" não casa com "3 dias úteis"."""
    alvo = normalizar(trecho)
    uteis = r"(?! uteis)" if alvo.endswith((" dia", " dias", " horas")) else ""
    return re.search(rf"(?<!\w)(?<!\d[.,:/]){re.escape(alvo)}(?!\w)(?![.,:/]\d){uteis}", normalizar(texto)) is not None


def numeros(texto: str) -> set[str]:
    """Números citados, comparáveis entre si: "R$ 1.500,00" vira "1500", "08:00" vira "8", "07:30" vira "7:30", "05" vira "5"."""
    return {re.sub(r"\.(?=\d{3}\b)", "", n) for n in re.findall(r"\d+(?:[.:,]\d+)*", normalizar(texto))}


def dias_em_horas(texto: str) -> set[str]:
    """Conversões exatas dos prazos do texto: "72 horas" permite dizer "3 dias", e "2 dias" permite "48 horas". Dia útil não converte."""
    t = normalizar(texto)
    dias = {str(int(h) // 24) for h in re.findall(r"\b(\d+) horas(?! uteis)", t) if int(h) % 24 == 0 and int(h) > 0}
    return dias | {str(int(d) * 24) for d in re.findall(r"\b(\d+) dias?\b(?! uteis)", t)}
