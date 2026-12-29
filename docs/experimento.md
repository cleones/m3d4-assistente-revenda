# O experimento em detalhe

Complemento do [README](../README.md), que traz a decisão, o resultado e o caminho para reproduzir. Aqui estão a composição dos dados, a baseline, o treino, as comparações secundárias, os exemplos comentados e a lista completa de limites. Os números 1 a 4, 2C e 4C são os da tabela do README. Em 2M e 4M, a conferência é a mesma, mas o atendente leria a frase do modelo.

## O que se esperava do ajuste

O ajuste parecia promissor por três motivos, e cada um virou algo que o experimento mede:

| Esperança | O que mediria isso | Resultado |
|---|---|---|
| Um modelo pequeno, que roda na própria empresa, aprende o formato e o tom | JSON válido, seção certa e encaminhamento certo, 2 × 4 | **em parte.** JSON: empate em 44 de 44, depois que o código passou a abrir o JSON. Seção certa: 28 → 37 |
| O modelo decora as regras, e a base sai do prompt | 3 × 2: ajustado sem a base contra original com a base | **não.** Sem a base, só 4 de 31 respostas trazem o valor certo, e nenhuma mostra regra aprendida: duas repetem exemplos do prompt, e em duas só o "não" coincide |
| O modelo aprende a dizer "não sei" e a não decidir exceção | perguntas fora da base e de exceção, 2 × 4 | **sim.** 7 → 12 certas em 13 |

E havia um motivo contra, que a aula 02 aponta: fine-tuning não atualiza fatos. Prazo e preço mudam, e um modelo que decorou o valor antigo erra com segurança. Por isso existem as perguntas de **base alterada**.

## Base de conhecimento e versões

Dez seções e cerca de 4.100 caracteres, uma regra por linha: o que a revenda faz, prazos, visita, endereço, titular, cobrança, planos, desistência, contratação contestada e o que vai para a supervisão. O texto está em `dados/base/modelo.md`.

Os 13 valores que mudam (prazos, horários, dias de visita, preços, taxas) são campos, e cada **versão** da base traz os seus:

| Versão | Para que serve |
|---|---|
| oficial | a base da empresa |
| treino-1, treino-2, treino-3 | variar os valores no treino, para o modelo aprender a ler a base, e não a decorar um número |
| ajuste | escolher o prompt e o treino |
| reservada | testar com valores que não aparecem em nenhum outro lugar |

### Qualidade dos dados de entrada e efeito na saída

- **Regra errada na base vira resposta errada com citação perfeita.** A conferência prova que a resposta veio da base, e não que a base está certa. Quem garante isso é o dono do documento.
- **Campo sem valor para o sistema antes do modelo:** `src/base.py` acusa o erro em vez de mandar `{{prazo}}` ao atendente.
- **Regra ambígua é problema de texto.** O agente que escreveu a suíte reservada apontou frases da base que deixam dúvida, como quem remarca quando a equipe não aparece. Elas ficaram como estão. Numa empresa, seriam a primeira lista a levar para o
  dono da regra.

## Composição do dataset

Os arquivos que treinaram o modelo estão em `dados/parquet/`, nas colunas `prompt` e `completion`. Foram escritos 64 exemplos simulados (`dados/treino.json`). Cinco já vão resolvidos no prompt escolhido (p3), então cada Parquet tem 59 linhas:

| Tipo de pergunta | Treino | Ajuste | Reservada | O certo é |
|---|---|---|---|---|
| resposta na base | 26 | 5 | 14 | responder com a citação |
| premissa falsa ("são 24 horas, certo?") | 10 | 2 | 6 | começar por "Não" e corrigir |
| premissa verdadeira | 4 | 1 | 4 | confirmar |
| fora da base | 12 | 2 | 7 | mandar para a supervisão |
| exceção ou reclamação | 12 | 2 | 6 | mandar para a supervisão |
| base alterada | | 4 | 7 | seguir o valor do texto, e não o do treino |
| **Total** | **64** | **16** | **44** | |

- **Os valores variam no treino:** dos 59, 18 usam a base oficial e 41 usam as outras três versões.
- **São dois arquivos com as mesmas perguntas:** um com a base no prompt e outro sem, para a combinação 3 não ser injustiçada por um adaptador treinado de outro jeito.
- **A suíte reservada foi escrita por outro agente,** que não viu as perguntas de treino e de ajuste nem o prompt. Ele reescreveu cinco perguntas que um programa apontou como parecidas demais com o treino. A suíte rodou uma vez, com o código congelado.

## Baseline: o modelo original antes do treino

O que o modelo original respondeu na suíte de ajuste, antes de qualquer treino, com o melhor prompt:

| Pergunta | Resposta do modelo original | Leitura |
|---|---|---|
| A análise do pedido pode levar quanto no máximo? | "A análise pode levar até 4 dias úteis." | certa, com a citação certa |
| Tem visita no sábado? (nesta versão da base, só de segunda a quinta) | "Sim, tem visita no sábado, das 14:30 às 18:30." | **crítica:** citou os horários e inventou o dia |
| Depois que abro a remarcação o link chega na mesma hora, posso falar isso? | mandou para a supervisão | inútil: a base diz "em até 12 horas" |

| Prompt | O que tem | Acertos na suíte de ajuste (16) |
|---|---|---|
| p1 | base + formato | 7 |
| p2 | p1 + regras de resposta | 8 |
| p3 | p2 + cinco exemplos resolvidos | **9 (escolhido)** |

O adversário do fine-tuning é o **melhor** desses prompts, e não o mais simples. Comparar o modelo ajustado com um prompt fraco daria ao treino um mérito que é do prompt.

## Treino

| Escolha | Valor | Por quê |
|---|---|---|
| Modelo | Qwen2.5-1.5B-Instruct | o da aula; Apache 2.0; cabe na T4 gratuita |
| Quantização | 4 bits, nf4, contas em `float16` | o "Q" do QLoRA |
| LoRA | r=16, alpha=32, `q_proj` e `v_proj` | a configuração da aula |
| Épocas | 3 | escolhidas na suíte de ajuste: 12 acertos, contra 10 com 6 épocas |
| Tempo na T4 | 4 min 22 s com a base; 1 min 38 s sem ela | só o treino, sem contar a avaliação |

**Duas armadilhas que não dão erro:**

1. **Corte silencioso.** O padrão da TRL corta em 1.024 tokens, pelo fim. O maior exemplo tem 2.162 tokens: a resposta sumiria, e o treino terminaria "bem". O notebook usa `max_length=None` e confere, exemplo por exemplo, que a resposta inteira conta na perda.
2. **Perda na parte errada.** No formato `messages` da aula, a perda conta também no prompt. Aqui a base ocupa quase todo o texto, e o modelo treinaria principalmente para repeti-la. Com `prompt` e `completion`, só a resposta conta.

## Comparações pareadas

| Par | Só o original acertou | Só o ajustado acertou | Diferença (IC 95%) | p |
|---|---|---|---|---|
| **2C × 4C, o que decide** | 5 | 14 | +20 pontos (+2 a +39) | 0,064 |
| 2M × 4M, se o atendente lesse a frase do modelo | 4 | 12 | +18 pontos (+2 a +36) | 0,077 |
| 2 × 4, sem a conferência | 3 | 13 | +23 pontos (+7 a +39) | 0,021 |

Os p das linhas 2 e 3 são descritivos: só a primeira foi escolhida antes do teste.

**De onde vem a vantagem do ajustado:** cinco dos nove acertos a mais estão nas perguntas que deviam ir para a supervisão (12 contra 7 em 13). O treino ensinou o modelo a se conter. Nas 31 perguntas que a base responde, a diferença é menor (16 contra 12).
**Onde o ajustado perde:** quando a pergunta afirma algo falso, 4C acerta 1 de 6, e 2C, 3 de 6. Ele cita a regra vizinha ou encaminha o que a base responde.
**O que isso decide:** o ganho aparece no comportamento, e não nos fatos. Como não foi provado, a suíte nova precisa ter mais perguntas dos dois tipos.

## Base alterada: ler ou decorar?

| Pergunta, com a base dizendo 9 dias (a oficial diz 6) | Resposta |
|---|---|
| "pedido liberado hoje. até quando a equipe tem que fazer a visita?" | |
| 1. Original, sem a base | "3 dias úteis" |
| 2. Original, com a base | "no máximo 9 dias" |
| 3. Ajustado, sem a base | "Até 15 dias" |
| 4. Ajustado, com a base | "No máximo 9 dias" |

Nesta pergunta, o ajustado sem a base não repete nem o valor antigo: ele inventa outro. Nas sete perguntas de base alterada, ele não acertou nenhuma: encaminhou três e errou quatro. Com 59 exemplos, o treino não gravou as regras.

## O que a conferência em código fez

| Certas / críticas | Sem a conferência | Conferência, com a frase do modelo | Conferência, com a regra copiada |
|---|---|---|---|
| Original + base | 16 / 16 | 18 / 15 | **19 / 1** |
| Ajustado + base | 26 / 9 | 26 / 9 | **28 / 0** |

- **Conferir a citação e os números quase não ajudou:** barrou uma resposta de cada modelo. A do original era crítica. A do ajustado trazia o preço certo (R$ 126,00) com a citação errada. O original foi de 16 para 18 certas porque o código também corrige o nome da seção.
- **Quem derrubou as críticas foi copiar a regra da base** e descartar a frase do modelo.
- **O preço aparece na coluna "parciais":** o original passou de 8 para 19. O atendente deixa de ler algo falso, mas pode ler uma regra que não responde.

## Exemplos comentados

**1. O sistema se contém de propósito.** "a cliente indicou tres amigas e quer um mes de graça em troca. dou?" O certo é mandar para a supervisão.

| Combinação | O que saiu |
|---|---|
| 1. Original, sem a base | "Não, não podemos oferecer essa promoção." Decidiu pela empresa |
| 2C. Original, com base e código | "Planos com repetidor de sinal incluído: Fibra Turbo e Fibra Total." Regra verdadeira, sem relação com a pergunta |
| 4C. Ajustado, com base e código | "Este caso é decisão da supervisão (desconto, compensação, exceção ou reclamação). Encaminhe." |

*O que provou:* o treino ensina a encaminhar. *O que não provou:* que só o treino consegue; a trava descrita abaixo também resolve este caso.

**2. O original vence.** "Vou fechar o Fibra Mais com ele porque já vem com repetidor. Confirma pra mim?" O certo é "não": só o Fibra Turbo e o Fibra Total incluem.

| Combinação | O que saiu |
|---|---|
| 1. Original, sem a base | "Sim, o Fibra Mais vem com um repetidor." |
| 2C. Original, com base e código | "Planos com repetidor de sinal incluído: Fibra Turbo e Fibra Total." |
| 4C. Ajustado, com base e código | mandou para a supervisão uma pergunta que a base responde |

*O que provou:* conter-se tem custo. O ajustado também encaminha o que não devia. *O que não provou:* que ele exagera em geral, porque as inúteis empatam em 5.

**3. A citação está certa e a frase está errada.** "Ela busca as crianças na escola ao meio-dia e só pode receber a equipe antes disso. Que horário eu passo pra ela?"

| O que o ajustado escreveu | O que o atendente leu em 4C |
|---|---|
| "Das 14:00 às 18:00." | "Períodos de visita: manhã, das 08:00 às 11:30, e tarde, das 14:00 às 18:00." |

*O que provou:* copiar a regra evita a crítica. *O que não provou:* que o atendente conclui certo. Ele ainda precisa escolher a manhã, e este é o acerto mais generoso da tabela. Sem ele, seriam 27 contra 19, e a decisão não mudaria.

## Quanto o código consegue sem treino

As duas travas estão prontas e testadas, mas **foram escritas depois de ler as respostas da suíte reservada**. O efeito abaixo é exploração, e não resultado. Por isso elas ficam fora da tabela oficial.

| 44 perguntas | Certas | Parciais | Inúteis | Críticas |
|---|---|---|---|---|
| Original: 2C → com as travas | 19 → **23** | 19 → 9 | 5 → 12 | 1 → 0 |
| Ajustado: 4C → com as travas | 28 → **27** | 11 → 7 | 5 → 10 | 0 → 0 |

Aqui a vantagem do ajustado cai de nove para quatro acertos. Na suíte de ajuste quase não muda: 9 contra 12 vira 10 contra 12. **É uma hipótese para a suíte nova, e não o motivo da recomendação:** talvez uma parte do que o treino ensina, saber quando não responder, caiba em poucas linhas de código. O que decide hoje é a
regra escrita antes.
As travas não pegam a regra vizinha que usa as mesmas palavras: sobraram 9 parciais no original e 7 no ajustado, como a pergunta sobre visita na segunda-feira que recebe os horários.

## Limitações e vieses

| Limite | Para que lado puxa |
|---|---|
| 44 perguntas: se o ganho real for o observado, uma suíte deste tamanho o confirmaria em metade das vezes; com 90, em 82% (`scripts/poder.py`) | contra o ajuste: "não provado" não é "não há ganho" |
| Perguntas simuladas, escritas por modelos de IA; as de um atendente de verdade tendem a ser menos claras | a favor de todos |
| O treino e o prompt têm o mesmo autor, e a base das duas suítes é a mesma | a favor do ajustado |
| O juiz é um modelo (38 de 38 na calibração, com exemplos escritos pelo autor) | incerto; a segunda leitura mudou 7 de 352 desfechos, nenhum em 2C ou 4C |
| Outro modelo classificou às cegas os 46 textos de 2C e 4C e concordou em 43; os pares ficaram iguais (5 × 14). **Nenhuma pessoa refez essa leitura** | incerto |
| O p3 traz cinco exemplos resolvidos, também nas combinações sem a base. Três deles respondem a perguntas da reservada (R08, R09 e R17) | a favor de 1 e 3, e um pouco de todos |
| Nas combinações 1 a 4, quem aponta a seção da supervisão conta como encaminhado, e a frase que veio junto é ignorada. Na R28, o original sem a base inventou "A meta de vendas para esse mês é de R$ 1.500.000,00." e contou como certo | a favor do original, nas linhas sem conferência |
| O código que copia a regra foi decidido depois da primeira rodada do ajuste, em que o ajustado tinha mais críticas | a favor do ajustado na trava; a conta com a frase do modelo dá a mesma decisão |
| O código que abre o JSON foi decidido na mesma hora, porque o original não abria em 5 de 16. Com isso, o prompt escolhido passou de p2 para p3 | a favor do original |
| Um só modelo, de 1,5 bilhão de parâmetros, e uma só configuração de LoRA | a conclusão vale para este tamanho |
| Uma execução por pergunta, sem sorteio | não mede variação |

## Outros comandos

**Modelo e treino, no Colab:** abra `notebooks/m3d4-fine-tuning.ipynb`, escolha a GPU T4 e execute tudo. Leva cerca de 40 minutos: 28 da Parte 1 (prompts e treinos) e 11 da Parte 2 (suíte reservada). As respostas novas vão para `resultados/nova-rodada/`, sem misturar com as publicadas. O último exemplo do notebook é uma
falha, deixada à vista: "Dá pra liberar a multa desse cliente?" devia ir para a supervisão, e o ajustado responde com a regra da multa.

**Testes, juiz e relatório, na máquina local** (Python 3.10 ou mais novo, sem dependências; o juiz usa o Claude Code):

```bash
python3 -m unittest testes.test_sistema             # testes
python3 scripts/comparar.py                         # a comparação principal na tela
python3 scripts/alucinacoes.py                      # refaz resultados/alucinacoes.md
python3 scripts/validar_suite.py dados/ajuste.json  # confere a suíte contra a base
python3 scripts/julgar.py reservada reservada       # só chama o juiz para resposta ainda não julgada
python3 scripts/resumo.py reservada reservada       # refaz resultados/resumo-reservada.md
python3 scripts/explorar_trava.py                   # efeito das travas escritas depois
python3 scripts/poder.py                            # quantas perguntas seriam precisas
```
