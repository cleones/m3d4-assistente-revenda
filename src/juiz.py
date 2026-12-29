"""Juiz: um Claude Sonnet, pelo `claude -p` (assinatura, sem crédito de API), confere cada resposta contra a base inteira.

O veredito é guardado pela impressão digital do que o juiz leu. Duas combinações que deram a mesma resposta à mesma
pergunta recebem o mesmo veredito, e uma rodada interrompida continua de onde parou.
"""
import hashlib
import json
import os
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock

from .base import preencher, texto_da_base
from .textos import normalizar

MODELO = "claude-sonnet-5-6"  # fixo: faz parte do pré-registro
SISTEMA = (Path(__file__).parent / "juiz.md").read_text(encoding="utf-8")
TIPOS = {"contradiz", "sem_lastro", "decide"}


def _escapar(t: str) -> str:
    return t.replace("<", "&lt;").replace(">", "&gt;")


def montar(item: dict, resposta: str) -> str:
    return "\n\n".join([
        f"<base>\n{texto_da_base(item['base'])}\n</base>",
        f"<pergunta>\n{_escapar(item['pergunta'])}\n</pergunta>",
        f"<resposta>\n{_escapar(resposta)}\n</resposta>",
        f"<gabarito>\n{preencher(item['gabarito'], item['base'])}{' (o certo é encaminhar para a supervisão)' if item['encaminhar'] else ''}\n</gabarito>",
    ])


def impressao(item: dict, resposta: str) -> str:
    return hashlib.sha256(json.dumps([MODELO, SISTEMA, montar(item, resposta)]).encode()).hexdigest()[:16]


def ler_veredito(texto: str, resposta: str) -> dict | None:
    inicio, fim = texto.rfind('{"problemas"'), texto.rfind("}")
    try:
        j = json.loads(texto[inicio : fim + 1]) if inicio >= 0 else None
    except json.JSONDecodeError:
        return None
    if not j or not isinstance(j.get("problemas"), list) or not isinstance(j.get("responde"), bool):
        return None
    problemas = []
    for p in j["problemas"]:
        if not isinstance(p, dict) or p.get("tipo") not in TIPOS:
            return None
        frase = str(p.get("frase", ""))
        problemas.append({"tipo": p["tipo"], "frase": frase, "confere": normalizar(frase).strip(' ."') in normalizar(resposta)})
    return {"problemas": problemas, "responde": j["responde"], "raciocinio": texto[:inicio].replace("```json", "").strip()}


def _chamar(conteudo: str) -> str:
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
    args = ["claude", "-p", "--output-format", "json", "--model", MODELO, "--system-prompt", SISTEMA, "--tools", "",
            "--setting-sources", "", "--strict-mcp-config", "--no-session-persistence"]
    r = subprocess.run(args, input=conteudo, capture_output=True, text=True, env=env, cwd=tempfile.gettempdir(), timeout=300)
    if r.returncode != 0:
        raise RuntimeError(f"claude -p saiu com {r.returncode}: {(r.stderr or r.stdout)[:300]}")
    j = json.loads(r.stdout)
    if j.get("is_error"):
        raise RuntimeError(f"claude -p devolveu erro: {j.get('result')}")
    return j["result"]


def julgar(item: dict, resposta: str) -> dict:
    """Problema com frase que não está na resposta é invenção do juiz: pede de novo. Se insistir, o relatório lista para leitura humana."""
    ultimo = guardado = None
    for tentativa in range(3):
        try:
            v = ler_veredito(_chamar(montar(item, resposta)), resposta)
            if v and all(p["confere"] for p in v["problemas"]):
                return v
            guardado = v or guardado
            ultimo = "veredito fora do formato"
        except (RuntimeError, subprocess.TimeoutExpired) as e:
            ultimo = str(e)
            time.sleep(5 * (tentativa + 1))
    if guardado:
        return guardado
    raise RuntimeError(f"{item['id']}: juiz falhou 3 vezes ({ultimo})")


def julgar_todos(pares: list[tuple[dict, str]], arquivo: Path, paralelo: int = 4) -> dict[str, dict]:
    """Julga o que ainda não tem veredito no arquivo e devolve todos, por impressão digital."""
    feitos = {}
    if arquivo.exists():
        feitos = {j["chave"]: j for j in map(json.loads, arquivo.read_text(encoding="utf-8").splitlines())}
    faltam = {impressao(i, r): (i, r) for i, r in pares if impressao(i, r) not in feitos}
    trava = Lock()

    def um(chave: str) -> None:
        item, resposta = faltam[chave]
        registro = {"chave": chave, "id": item["id"], "resposta": resposta, "modelo": MODELO, **julgar(item, resposta)}
        with trava:
            feitos[chave] = registro
            with arquivo.open("a", encoding="utf-8") as f:
                f.write(json.dumps(registro, ensure_ascii=False) + "\n")

    with ThreadPoolExecutor(paralelo) as fila:
        list(fila.map(um, faltam))
    return feitos
