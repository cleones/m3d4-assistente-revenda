# Arquitetura

## Fluxo de uma pergunta

| Passo | O que acontece | Se der errado | Código |
|---|---|---|---|
| **1. Base** | o texto das regras é montado com os valores da versão em uso | campo sem valor: erro na hora, antes de chamar o modelo | `src/base.py` |
| **2. Contexto** | a base vai no `system`, entre `<base>` e `</base>`; depois vêm as regras de resposta e o formato. A pergunta vai no `user` | | `src/prompt.py` |
| **3. Modelo** | o código escreve o começo (`{"secao": "`), e o modelo completa o JSON com `secao`, `encaminhar`, `trecho` e `resposta`, nesta ordem: primeiro acha a regra, depois decide, prova e responde | | notebook |
| **4. Leitura** | aceita cerca de código, texto em volta do JSON e aspas sem escape dentro da citação | ilegível: texto fixo que manda para a supervisão | `src/saida.py`, `ler` |
| **5. Conferência** | confere a citação e os números (abaixo) | texto fixo que manda para a supervisão | `src/saida.py`, `finalizar` |
| **6. Resposta** | o atendente lê a regra da base, copiada pelo código, e a seção de onde ela saiu; a frase do modelo é descartada | | `src/saida.py` |

## A conferência em código

O modelo só aponta a regra. Quatro passos decidem o que sai, e nenhum depende dele:

1. **A citação existe.** O `trecho` tem de estar na base, palavra por palavra. Acento, maiúscula, aspas, pontuação das pontas e título colado não contam. Citação com reticências ou em várias linhas vale se todos os pedaços estiverem na mesma seção.
   Citação com menos de quatro palavras e sem um valor com unidade não prova nada: "o SAC da operadora" aparece em várias regras.
2. **Os valores estão na mesma seção.** Todo valor da resposta aparece, **com a unidade**, na seção citada ou na pergunta. Com a base dizendo "6 dias", não passam "48 horas", "6 horas" nem "6 dias úteis". Horário vale como par ("das 7 às 11"), e preço, com a forma de pagamento.
   Formas do mesmo valor são aceitas ("08h" e "08:00", "74 reais" e "R$ 74,00", "72 horas" e "3 dias").
3. **Encaminhamento é texto fixo.** Vale o campo `encaminhar`, a seção "nenhuma" ou a palavra "supervisão" na resposta. O que o modelo escreveu é descartado, e o código põe a frase. Assim ele não promete prazo, canal nem desconto da supervisão.

4. **O texto que sai é a regra, copiada da base.** O código procura a linha inteira que o modelo citou. Se a resposta dele copia outra linha da mesma seção, vale essa. Na primeira rodada do ajuste, as respostas críticas citavam um trecho verdadeiro e erravam na frase ("Não. Todos os planos já vêm com o repetidor").

A seção mostrada ao atendente é sempre uma em que a citação está. Se ela está em mais de uma, vale a que o modelo indicou.

**O que ela não pega**, e o juiz mede na avaliação:

- **Regra verdadeira que não responde à pergunta:** o preço de outro plano, ou a regra vizinha. O atendente não lê nada falso, mas pode sair sem a resposta.
- **Pergunta que devia ir para a supervisão e recebe uma regra:** a regra é verdadeira, e a decisão continua sendo de outra pessoa.

### O que a suíte reservada mostrou, e o que fecha cada falha

Na combinação recomendada (original, base e código), sobraram 1 crítica e 19 regras fora de lugar em 44 perguntas.

| Falha | Por que passou | O que fecha | Onde |
|---|---|---|---|
| "aquele de 650 mega" virou o plano de 1300/650 | a citação existe, e a frase não tinha número para conferir | velocidade é consulta de tabela: o código acha a linha pelo download | `plano_pela_velocidade` |
| o que fazer com o roteador no fim do contrato recebeu a lista de planos com repetidor | a conferência vê se a regra existe, e não se responde | regra sem palavra em comum com a pergunta vira encaminhamento | `tem_relacao` |
| se há visita na segunda-feira recebeu os horários | as duas regras falam de visita | nada barato em código; mostrar a seção inteira ou usar um modelo maior | não feito |

As duas primeiras estão em `src/relacao.py`, com teste. Foram escritas depois de ler as respostas e por isso não entram no resultado oficial. O efeito está em `resultados/exploratorio-trava.md`.

## Estrutura de contexto

```text
system
  papel: assistente interno, quem pergunta é o atendente
  <base> dez seções, uma regra por linha </base>
  regras de resposta: o que preencher em cada campo e quando encaminhar
  formato: o JSON esperado
  (p3) cinco exemplos, com os valores da mesma versão da base
user
  a pergunta do atendente
```

Uma regra por linha é o que torna a citação literal possível: a prova é uma linha inteira ou parte dela. A base tem cerca de 4.100 caracteres e cabe toda no prompt. Com dezenas de documentos, o passo 2 passaria a buscar só os trechos da
pergunta (RAG), e a conferência continuaria igual.

## Versões da base

O texto tem campos (`{{prazo_instalacao}}`), e cada versão traz os seus valores. São seis: a oficial, três de treino, uma de ajuste e uma reservada. Elas servem para separar duas coisas que uma base só confundiria: **seguir o texto que está no prompt** e
**repetir o que foi visto no treino**.

## Treino

| Escolha | Valor | Por quê |
|---|---|---|
| Modelo | Qwen2.5-1.5B-Instruct, revisão `989aa79` | o da aula; Apache 2.0; cabe na T4 |
| Quantização | 4 bits, nf4, contas em `float16` | é o "Q" do QLoRA; a T4 não faz `bf16` |
| LoRA | r=16, alpha=32, dropout 0,05, `q_proj` e `v_proj` | configuração da aula, mantida para não somar variáveis |
| Formato | `prompt` + `completion` | a perda conta só na resposta; com `messages` contaria também na base |
| `max_length` | sem corte | o padrão da TRL (1024 tokens) corta pelo fim e apagaria a resposta, sem erro |
| Lote | 1, com acúmulo de 4 | o mesmo lote efetivo da aula, com exemplos bem mais longos |

O notebook confere, exemplo por exemplo, que os tokens que contam na perda são exatamente a resposta esperada.
