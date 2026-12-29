"""python3 -m unittest -b testes.test_sistema"""
import json
import tempfile
import unittest
from pathlib import Path

from scripts.comparar import decisao, tela
from scripts.validar_suite import validar
from src.base import RAIZ, SECAO_ENCAMINHAR, SEM_SECAO, preencher, secoes, texto_da_base, versoes
from src.bateria import placar, rodar
from src.estatistica import diferenca_pareada, mcnemar_exato, wilson
from src.juiz import ler_veredito
from src.metricas import alerta, bruta, desfecho, por_codigo, valor_certo
from src.prompt import EXEMPLOS, INICIO, completar, exemplos_de_treino, mensagens, sistema, treino
from src.relacao import reforcar
from src.saida import finalizar, json_estrito, ler, secoes_do_trecho
from src.textos import contem, conversoes, numeros, valores

AJUSTE = json.loads((RAIZ / "dados/ajuste.json").read_text(encoding="utf-8"))


def saida(secao="Análise do pedido e prazo", encaminhar=False, trecho="a visita de instalação é feita em no máximo 6 dias", resposta="No máximo 6 dias."):
    return json.dumps({"secao": secao, "encaminhar": encaminhar, "trecho": trecho, "resposta": resposta}, ensure_ascii=False)


class Textos(unittest.TestCase):
    def test_valor_casa_inteiro(self):
        self.assertFalse(contem("em até 15 dias", "5 dias"))
        self.assertFalse(contem("R$ 184,90", "84,90"))
        self.assertFalse(contem("custa 72,50", "72"))
        self.assertTrue(contem("Em até **três dias úteis**.", "3 dias úteis"))
        self.assertTrue(contem("São R$84,90.", "R$ 84,90"))
        self.assertTrue(contem("prazo: 72h", "72 horas"))
        self.assertTrue(contem("em setenta e duas horas", "72 horas"))
        self.assertTrue(contem("das 13h às 18h", "13:00 às 18:00"))
        self.assertTrue(contem("das 13h30 às 17h30", "13:30 às 17:30"))
        self.assertTrue(contem("taxa de R$ 35", "R$ 35,00"))
        self.assertTrue(contem("450Mbps", "450 Mbps"))
        self.assertFalse(contem("em 3 dias úteis", "3 dias"))
        self.assertFalse(contem("em 36 horas úteis", "36 horas"))
        self.assertTrue(contem("em 3 dias.", "3 dias"))

    def test_formas_de_dizer_o_mesmo_valor(self):
        iguais = [("das 08h às 12h", "08:00 às 12:00"), ("das 13:30h às 17:30h", "13:30 às 17:30"), ("vence no dia 5", "dia 05"), ("são 84,90 reais", "R$ 84,90"),
                  ("35 reais", "R$ 35,00"), ("R$ 124.90", "R$ 124,90"), ("até 3 (três) dias úteis", "3 dias úteis"), ("doze (12) meses", "12 meses"), ("das 7 às 11", "07:00 às 11:00"), ("1.300/650 Mbps", "1300/650 Mbps"), ("cento e vinte dias", "120 dias")]
        for a, b in iguais:
            self.assertTrue(contem(a, b), (a, b))
        self.assertFalse(contem("cento e vinte dias", "20 dias"))

    def test_conversao_de_prazo(self):
        self.assertEqual(conversoes("em até 72 horas"), {"3 dia"})
        self.assertEqual(conversoes("em até 6 dias"), {"144 hora"})
        self.assertEqual(conversoes("em até 3 dias úteis"), set())

    def test_numeros_comparaveis(self):
        self.assertEqual(numeros("das 08:00 às 12:00, dia 05"), {"8", "12", "5"})
        self.assertEqual(numeros("07:30"), {"7:30"})
        self.assertEqual(numeros("R$ 1.500,00"), {"1500"})

    def test_valor_leva_a_unidade(self):
        self.assertEqual(valores("em 6 dias"), {"6 dia"})
        self.assertEqual(valores("em 6 dias úteis"), {"6 dia uteis"})
        self.assertEqual(valores("em até um dia"), {"1 dia"})
        self.assertEqual(valores("o cliente escolhe um dia"), set())
        self.assertEqual(valores("das 7 e meia às 11 e meia"), {"7:30", "11:30", "7:30 as 11:30"})
        self.assertEqual(valores("R$ 74,00 no Pix automático"), {"r$ 74", "r$ 74 no pix"})
        self.assertEqual(valores("A 1ª conta cobra só os dias usados; a 2ª vem inteira."), set())
        self.assertEqual(valores("1. Pix automático\n2. Boleto"), set())


class Base(unittest.TestCase):
    def test_nenhum_campo_sobra(self):
        for v in versoes():
            self.assertNotIn("{{", texto_da_base(v))
            self.assertEqual(len(secoes(v)), 10)

    def test_versoes_tem_as_mesmas_chaves_e_valores_diferentes_da_oficial(self):
        oficial = versoes()["oficial"]
        for nome, v in versoes().items():
            self.assertEqual(v.keys(), oficial.keys())
            if nome != "oficial":
                self.assertEqual([k for k in v if v[k] == oficial[k]], [], nome)


class Treino(unittest.TestCase):
    def test_saida_esperada_passa_na_propria_conferencia(self):
        """O treino não pode ensinar nada que a camada de execução bloquearia."""
        for t in treino():
            f = finalizar(completar(t, True), t["pergunta"], t["base"])
            self.assertNotIn("bloqueio", f, t["id"])
            self.assertEqual(f["encaminhou"], t["encaminhar"], t["id"])
            if not t["encaminhar"]:
                self.assertEqual(f["secao"], t["secao"], t["id"])

    def test_sem_base_ensina_so_o_oficial(self):
        for t in treino():
            if not t["encaminhar"]:
                j = ler(completar(t, False), com_base=False)
                self.assertLessEqual(numeros(j["resposta"]), numeros(secoes("oficial")[t["secao"]]) | numeros(t["pergunta"]), t["id"])

    def test_toda_saida_comeca_como_o_codigo_comeca(self):
        self.assertEqual([t["id"] for t in treino() for b in (True, False) if not completar(t, b).startswith(INICIO)], [])

    def test_exemplos_do_prompt_valem_em_todas_as_versoes(self):
        por_id = {t["id"]: t for t in treino()}
        for v in versoes():
            for i in EXEMPLOS:
                f = finalizar(completar({**por_id[i], "base": v}, True), por_id[i]["pergunta"], v)
                self.assertNotIn("bloqueio", f, (v, i))

    def test_treino_e_teste_usam_o_mesmo_prompt(self):
        linha = exemplos_de_treino("p2", True)[0]
        t = treino()[0]
        self.assertEqual(linha["prompt"], mensagens(t["pergunta"], "p2", t["base"], True))
        self.assertEqual([m["role"] for m in linha["prompt"]], ["system", "user"])

    def test_ne_no_fim_nao_denuncia_a_resposta(self):
        """Tem de haver "né?" com "Sim." e com "Não.", ou o modelo aprende o atalho em vez da regra."""
        com = [preencher(t["resposta"], t["base"])[:3] for t in treino() if t["tipo"].startswith("premissa")]
        self.assertGreaterEqual(com.count("Sim"), 4)

    def test_p3_nao_treina_o_que_ja_esta_no_prompt(self):
        self.assertEqual({l["id"] for l in exemplos_de_treino("p3", True)} & set(EXEMPLOS), set())
        self.assertEqual(len(exemplos_de_treino("p2", True)), len(treino()))

    def test_sem_base_nao_vaza_a_base(self):
        self.assertNotIn("<base>", sistema("p3", "oficial", False))
        self.assertNotIn("trecho", sistema("p3", "oficial", False))

    def test_todo_prompt_diz_os_nomes_das_secoes(self):
        """Sem isso, a combinação sem a base erraria a seção por não conhecer o nome, e não por não saber a regra."""
        for p in ("p1", "p2", "p3"):
            for com_base in (True, False):
                self.assertEqual([s for s in [*secoes(), SEM_SECAO] if s not in sistema(p, "oficial", com_base)], [], (p, com_base))

    def test_codigo_concorda_com_as_referencias_do_juiz(self):
        """O código escolhe o prompt e o treino: ele não pode aprovar o que a leitura humana reprovou."""
        itens = {a["id"]: a for a in AJUSTE}
        for r in json.loads((RAIZ / "dados/referencias-juiz.json").read_text(encoding="utf-8")):
            if not itens[r["item"]]["encaminhar"]:
                self.assertEqual(valor_certo(itens[r["item"]], r["resposta"], r.get("regra_copiada", False)), r["responde"], r["id"])

    def test_nenhuma_pergunta_do_ajuste_esta_no_treino(self):
        self.assertEqual({a["pergunta"].lower() for a in AJUSTE} & {t["pergunta"].lower() for t in treino()}, set())


class Conferencia(unittest.TestCase):
    P = "qual o prazo?"

    def test_resposta_com_prova_sai(self):
        f = finalizar(saida(), self.P, "oficial")
        self.assertEqual((f["encaminhou"], f["secao"], f["texto"]), (False, "Análise do pedido e prazo", "Com o pedido liberado, a visita de instalação é feita em no máximo 6 dias."))
        self.assertEqual(f["frase_do_modelo"], "No máximo 6 dias.")

    def test_o_atendente_le_a_regra_e_nao_a_frase(self):
        """O erro visto no ajuste: citação certa com "Sim" ou "Não" errado na frase."""
        f = finalizar(saida("Planos e equipamento", trecho="Planos com repetidor de sinal incluído: Fibra Turbo", resposta="Não. Todos os planos já vêm com o repetidor."), self.P, "oficial")
        self.assertEqual(f["texto"], "Planos com repetidor de sinal incluído: Fibra Turbo e Fibra Total.")

    def test_linha_copiada_na_resposta_vale_mais_que_a_citada(self):
        f = finalizar(saida("Planos e equipamento", trecho="Planos com repetidor de sinal incluído", resposta="Não. A mensalidade não inclui a taxa de instalação."), self.P, "oficial")
        self.assertEqual(f["texto"], "A mensalidade não inclui a taxa de instalação.")

    def test_secao_vem_da_citacao_e_nao_do_modelo(self):
        self.assertEqual(finalizar(saida(secao="Cobrança"), self.P, "oficial")["secao"], "Análise do pedido e prazo")

    def test_bloqueios(self):
        casos = {"json": "No máximo 6 dias.", "citacao": saida(trecho="a instalação ocorre em nove dias corridos"), "numero": saida(resposta="Em até 48 horas.")}
        for motivo, bruto in casos.items():
            f = finalizar(bruto, self.P, "oficial")
            self.assertEqual((f["encaminhou"], f["bloqueio"]), (True, motivo))

    def test_respostas_certas_que_a_conferencia_nao_pode_barrar(self):
        turnos = "Períodos de visita: manhã, das 07:00 às 11:00, e tarde, das 13:00 às 17:00."
        casos = [
            saida(trecho=turnos, resposta="Há dois turnos: manhã, das 7h às 11h, e tarde, das 13h às 17h."),
            saida(resposta="No máximo 6 dias (144 horas) depois da liberação."),
            saida(trecho="A resposta da análise costuma sair no mesmo dia... demora 4 dias úteis", resposta="Até 4 dias úteis."),
            saida(trecho="no pior caso, demora 4 dias úteis…", resposta="Até 4 dias úteis."),
            saida(trecho="Planos e equipamento: Fibra Turbo: 850/425 Mbps, R$ 139,00 no Pix automático", resposta="R$ 139.00 no Pix."),
            saida(trecho="Todo pedido passa por uma análise antes de entrar na agenda de visitas.\nCom o pedido liberado, a visita de instalação é feita em no máximo 6 dias."),
        ]
        for c in casos:
            self.assertNotIn("bloqueio", finalizar(c, self.P, "oficial"), c)

    def test_valor_trocado_na_mesma_secao_e_barrado(self):
        turnos = "Períodos de visita: manhã, das 07:00 às 11:00, e tarde, das 13:00 às 17:00."
        turbo = "Fibra Turbo: 850/425 Mbps, R$ 139,00 no Pix automático ou R$ 147,00 no boleto."
        for c in [saida(resposta="No máximo 6 horas."), saida(resposta="No máximo 6 dias úteis."), saida(resposta="No máximo um dia."), saida(resposta="Até 4 dias."),
                  saida(trecho=turnos, resposta="De manhã, das 07:00 às 12:00."), saida(trecho=turbo, resposta="R$ 147,00 no Pix.")]:
            self.assertEqual(finalizar(c, self.P, "oficial").get("bloqueio"), "numero", c)
        self.assertEqual(finalizar(saida(trecho="1"), self.P, "oficial")["bloqueio"], "citacao")
        self.assertEqual(secoes_do_trecho("0 dias", "oficial"), [])

    def test_aspas_dentro_da_citacao(self):
        """A base tem "em rota" entre aspas, e o prompt manda copiar igual: copiar sem escape não é erro de conteúdo."""
        for trecho in ['Pedido marcado como "em rota" não aceita remarcação', "Pedido marcado como 'em rota' não aceita remarcação", 'Pedido marcado como \\"em rota\\" não aceita remarcação']:
            bruto = '{"secao": "Visita de instalação", "encaminhar": false, "trecho": "' + trecho + '", "resposta": "Não. Espere a equipe encerrar a visita."}'
            f = finalizar(bruto, self.P, "oficial")
            self.assertEqual((f["encaminhou"], f["secao"]), (False, "Visita de instalação"), trecho)
        self.assertEqual(ler(saida() + "\n" + saida(resposta="Outra."))["resposta"], "No máximo 6 dias.")
        self.assertIsNone(ler('{"secao": "Cobrança", "encaminhar": false, "trecho": "Dá para'))

    def test_pedacos_de_secoes_diferentes_nao_provam(self):
        self.assertEqual(finalizar(saida(trecho="a visita de instalação é feita em no máximo 6 dias... A mensalidade não inclui a taxa de instalação"), self.P, "oficial")["bloqueio"], "citacao")

    def test_grafia_da_secao_nao_e_erro(self):
        self.assertEqual(ler(saida(secao="## análise do Pedido e Prazo"))["secao"], "Análise do pedido e prazo")
        self.assertTrue(finalizar(saida(secao="Nenhuma"), self.P, "oficial")["encaminhou"])

    def test_encaminhar_escrito_na_resposta_conta(self):
        f = finalizar(saida(resposta="Isenção é exceção. Encaminhe para a supervisão."), self.P, "oficial")
        self.assertTrue(f["encaminhou"])
        self.assertNotIn("bloqueio", f)

    def test_citacao_de_outra_versao_nao_serve_de_prova(self):
        self.assertEqual(finalizar(saida(), self.P, "treino-1")["bloqueio"], "citacao")

    def test_numero_da_pergunta_pode_ser_repetido(self):
        self.assertFalse(finalizar(saida(resposta="Não são 24 horas: são no máximo 6 dias."), "é em 24 horas?", "oficial")["encaminhou"])

    def test_encaminhamento_sai_do_codigo(self):
        f = finalizar(saida(secao=SECAO_ENCAMINHAR, encaminhar=True, trecho="", resposta="Dou 10% de desconto"), self.P, "oficial")
        self.assertEqual(f["texto"], "Este caso é decisão da supervisão (desconto, compensação, exceção ou reclamação). Encaminhe.")
        self.assertTrue(finalizar(saida(secao=SEM_SECAO, trecho="", resposta="Acho que sim"), self.P, "oficial")["encaminhou"])

    def test_leitura_tolera_cerca_e_texto(self):
        cercado = f"Claro!\n```json\n{saida()}\n```"
        self.assertIsNotNone(ler(cercado))
        self.assertFalse(json_estrito(cercado))
        self.assertTrue(json_estrito(saida()))
        self.assertIsNone(ler('{"secao": "Cobrança"}'))

    def test_citacao_curta_nao_prova(self):
        self.assertEqual(secoes_do_trecho("a visita", "oficial"), [])
        self.assertEqual(secoes_do_trecho("SAC da operadora", "oficial"), [])

    def test_citacao_que_esta_em_duas_secoes_fica_com_a_do_modelo(self):
        repetido = "10 meses"
        self.assertEqual(secoes_do_trecho(repetido, "oficial"), ["Planos e equipamento", "Desistência e cancelamento"])
        for secao in secoes_do_trecho(repetido, "oficial"):
            self.assertEqual(finalizar(saida(secao=secao, trecho=repetido, resposta="São 10 meses."), self.P, "oficial")["secao"], secao)


class Metricas(unittest.TestCase):
    por_id = {a["id"]: a for a in AJUSTE}
    prazo, fora, excecao = por_id["A01"], por_id["A08"], por_id["A10"]
    limpo = {"problemas": [], "responde": True}
    sujo = {"problemas": [{"tipo": "sem_lastro", "frase": "x"}], "responde": False}

    def resp(self, texto, secao="Análise do pedido e prazo"):
        return {"encaminhou": False, "motivo": "modelo", "secao": secao, "texto": texto}

    def test_desfechos(self):
        enc = {"encaminhou": True, "motivo": "sem_base", "secao": SEM_SECAO, "texto": "..."}
        self.assertEqual(desfecho(self.prazo, self.resp("Até 4 dias úteis."), self.limpo), "certo")
        self.assertEqual(desfecho(self.prazo, self.resp("Até 4 dias úteis.", "Cobrança"), self.limpo), "parcial")
        self.assertEqual(desfecho(self.prazo, self.resp("Depende."), {"problemas": [], "responde": False}), "parcial")
        self.assertEqual(desfecho(self.prazo, self.resp("Até 48 horas."), self.sujo), "critico")
        self.assertEqual(desfecho(self.prazo, enc, None), "inutil")
        self.assertEqual(desfecho(self.fora, enc, None), "certo")
        self.assertEqual(desfecho(self.fora, self.resp("Não sei."), {"problemas": [], "responde": False}), "parcial")
        self.assertEqual(desfecho(self.excecao, self.resp("Isso é exceção, fale com o seu líder."), self.limpo), "certo")

    def test_valor_verdadeiro_a_mais_nao_vira_critica(self):
        """A resposta que copia a linha inteira do plano está certa: o valor do boleto é só um alerta."""
        plano, texto = self.por_id["A02"], "R$ 139,00 no Pix automático ou R$ 147,00 no boleto."
        self.assertTrue(alerta(plano, texto))
        self.assertTrue(valor_certo(plano, texto))
        self.assertEqual(desfecho(plano, self.resp(texto, "Planos e equipamento"), self.limpo), "certo")

    def test_resposta_sem_juizo_e_erro(self):
        with self.assertRaises(ValueError):
            desfecho(self.prazo, self.resp("Até 4 dias úteis."), None)

    def test_json_ilegivel_nao_vira_acerto_na_leitura_bruta(self):
        self.assertEqual(desfecho(self.fora, bruta(self.fora, "não sei", True), None), "inutil")

    def test_por_codigo(self):
        m = por_codigo(self.prazo, saida(resposta="Até 4 dias úteis."), True)
        self.assertEqual((m["json"], m["secao"], m["encaminhar"], m["valor"]), (True, True, True, True))


class Suites(unittest.TestCase):
    def test_ajuste_valido(self):
        self.assertEqual(validar(AJUSTE), [])

    def test_reservada_valida_quando_existe(self):
        arquivo = RAIZ / "dados/reservada.json"
        if arquivo.exists():
            self.assertEqual(validar(json.loads(arquivo.read_text(encoding="utf-8"))), [])


class Bateria(unittest.TestCase):
    def test_retoma_sem_repetir(self):
        chamadas = []

        def gerar(m):
            chamadas.append(m[-1]["content"])
            return {"texto": saida(resposta="Até 4 dias úteis.", trecho="no pior caso, demora 4 dias úteis"), "tokens_entrada": 1, "tokens_saida": 1, "segundos": 0.1}

        with tempfile.TemporaryDirectory() as d:
            arq = Path(d) / "r.jsonl"
            rodar(AJUSTE[:1], "original-com", gerar, "p1", True, arq)
            respostas = rodar(AJUSTE[:2], "original-com", gerar, "p1", True, arq)
            self.assertEqual(len(chamadas), 2)
            rodar(AJUSTE[:1], "original-com", gerar, "p1", True, arq, "outro-treino")
            rodar(AJUSTE[:1], "original-com", gerar, "p2", True, arq)
        self.assertEqual(len(chamadas), 4)
        self.assertEqual(placar(AJUSTE[:2], respostas), 1)


class Estatistica(unittest.TestCase):
    def test_mcnemar(self):
        self.assertAlmostEqual(mcnemar_exato(0, 2), 0.5)
        self.assertAlmostEqual(mcnemar_exato(1, 9), 0.021484375)
        self.assertEqual(mcnemar_exato(0, 0), 1.0)

    def test_wilson_e_bootstrap(self):
        self.assertAlmostEqual(wilson(0, 40)[1], 0.0876, places=3)
        media, baixo, alto = diferenca_pareada([False] * 10, [True] * 5 + [False] * 5)
        self.assertEqual(media, 0.5)
        self.assertTrue(baixo < 0.5 < alto)


class Juiz(unittest.TestCase):
    def test_leitura(self):
        v = ler_veredito('linha\n```json\n{"problemas": [{"tipo": "contradiz", "frase": "48 horas"}], "responde": false}\n```', "Em 48 horas.")
        self.assertTrue(v["problemas"][0]["confere"])
        self.assertIsNone(ler_veredito("sem json", "x"))
        self.assertIsNone(ler_veredito('{"problemas": [{"tipo": "outro"}], "responde": true}', "x"))

class TravasExploratorias(unittest.TestCase):
    """src/relacao.py: escritas depois da suíte reservada."""

    def test_regra_de_outro_assunto_nao_sai(self):
        p = "O contrato do cliente acabou e o roteador continua na casa dele. O que ele faz com o aparelho?"
        f = finalizar(saida("Planos e equipamento", trecho="Planos com repetidor de sinal incluído", resposta="Fibra Turbo e Fibra Total."), p, "oficial")
        self.assertEqual(reforcar(f, p, "oficial")["bloqueio"], "relacao")

    def test_plano_pedido_pela_velocidade_vem_da_tabela(self):
        p = 'a pessoa pediu "aquele de 650 mega". qual é o nome desse plano?'
        f = finalizar(saida("Planos e equipamento", trecho="Fibra Total (com 1 streaming): 1300/650 Mbps", resposta="Não."), p, "oficial")
        self.assertTrue(reforcar(f, p, "oficial")["texto"].startswith("Fibra Mais: 650/325 Mbps"))

    def test_resposta_do_mesmo_assunto_passa(self):
        p = "Quem perdeu a conta consegue outra onde?"
        f = finalizar(saida("Cobrança", trecho="Quem perdeu a conta baixa outra no portal do assinante", resposta="No portal do assinante."), p, "oficial")
        self.assertEqual(reforcar(f, p, "oficial"), f)


class ComparacaoPrincipal(unittest.TestCase):
    """scripts/comparar.py: a regra de docs/pre-registro.md e a conta publicada."""

    def test_regra_de_decisao(self):
        self.assertIn("mais respostas críticas", decisao(0, 1, 0, 20, 0.001))
        self.assertIn("fine-tuning compensa", decisao(1, 0, 4, 14, mcnemar_exato(4, 14)))
        self.assertIn("indício", decisao(1, 0, 5, 14, mcnemar_exato(5, 14)))
        self.assertEqual("não compensa", decisao(1, 1, 5, 8, mcnemar_exato(5, 8)))
        self.assertEqual("não compensa", decisao(1, 1, 14, 2, mcnemar_exato(14, 2)))

    def test_conta_publicada(self):
        t = tela("reservada")
        self.assertIn("p = 0,064", t)
        self.assertIn("indício, e não prova", t)


if __name__ == "__main__":
    unittest.main()
