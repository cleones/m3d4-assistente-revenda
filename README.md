# Fine-tuning de um assistente interno: vale a pena?

Micro-capstone M3D4 · Autor: Dhiego Cleones · Caso inspirado em uma revenda real; empresa, regras, prazos e preços foram gerados, para não expor o cliente

O atendente de uma revenda de internet pergunta, e o modelo responde só pelas regras da empresa. O projeto mede se ajustar um modelo pequeno (QLoRA) compensa em relação a só colocar a base de conhecimento no prompt.

**Recomendação: começar com o modelo original, a base no prompt e a conferência em código, sempre com revisão de uma pessoa. O fine-tuning ainda não entra.**

O ajustado acertou mais (28 contra 19 de 44), mas a diferença não passou o limite escrito antes do teste (p = 0,064, e o limite era 0,05). Pela regra, isso é indício, e não prova. E nenhum dos dois chegou às 36 certas exigidas para responder sem revisão. A decisão seria a mesma com a frase do próprio modelo na tela (26 contra 18, p = 0,077).

| Suíte reservada: 44 perguntas, uma rodada | Certas | Parciais | Inúteis | Críticas | O que mostra |
|---|---|---|---|---|---|
| 1. Original, sem a base | 7 | 2 | 2 | 33 | a baseline |
| 2. Original, com a base | 16 | 8 | 4 | 16 | o efeito do grounding |
| 3. Ajustado, sem a base | 11 | 1 | 7 | 25 | quanto o treino decora |
| 4. Ajustado, com a base | 26 | 5 | 4 | 9 | treino e grounding juntos |
| **2C.** A 2 com conferência em código e regra copiada | 19 | 19 | 5 | 1 | **decide, com a 4C** |
| **4C.** A 4 com conferência em código e regra copiada | 28 | 11 | 5 | 0 | **decide, com a 2C** |

*Crítica* é a resposta que contradiz a base, inventa ou decide uma exceção. *Parcial* é a regra verdadeira que não responde à pergunta. *Inútil* é mandar para a supervisão o que a base respondia.

| | Original + base + código (recomendado) | Ajustado + base + código |
|---|---|---|
| Ganha | nada para treinar nem hospedar à parte; trocar a base basta | manda para a supervisão 12 das 13 perguntas que deviam ir; o original manda 7 |
| Sacrifica | em 19 de 44, o atendente lê uma regra verdadeira que não responde | dataset, GPU e novo treino a cada troca do modelo de base |
| O que mudaria a escolha | | confirmar a vantagem em uma suíte nova, de cerca de 90 perguntas |

- **Efeito do grounding:** as respostas críticas do original caem de 33 para 16 em 44 (−39 pontos, p < 0,001).
- **Efeito do treino:** +20 pontos em certas (intervalo de +2 a +39). Quatorze perguntas só o ajustado acertou, e cinco só o original.
- **A decisão é apertada:** um par a menos do lado do original levaria o p a 0,031 e o resultado a "compensa". Por isso o próximo passo é uma suíte maior, e não descartar o treino.

## Onde está cada entregável

O enunciado escrito pede um assistente com base de conhecimento, comparado com e sem grounding. A aula em vídeo pede um modelo ajustado em um domínio real. O desenho atende aos dois com o mesmo experimento.

| Pedido | Onde está | Situação |
|---|---|---|
| Base de conhecimento utilizada | [seção](#base-de-conhecimento-utilizada) · `dados/base/` | pronta |
| Estrutura de contexto | [seção](#estrutura-de-contexto) · `src/prompt.py` | pronta |
| Exemplos de perguntas e respostas | [seção](#exemplos-de-perguntas-e-respostas) · `resultados/colab/` | pronta |
| Análise comparativa, com e sem grounding | [seção](#análise-comparativa) · `resultados/resumo-reservada.md` | pronta |
| Dataset em Parquet, cerca de 50 exemplos | [seção](#dataset-em-parquet) · `dados/parquet/` | dois arquivos de 59 linhas |
| Baseline documentada | [seção](#baseline-documentada) | pronta |
| QLoRA + LoRA no Google Colab | [seção](#treino-com-qlora) · `notebooks/` | três treinos na T4 |
| Avaliação quantitativa | [seção](#análise-comparativa) | 44 perguntas, uma rodada |
| Justificativa do caso de uso | [seção](#por-que-testar-fine-tuning-aqui) | pronta |

| Critério de aceitação | Como foi medido | Resultado |
|---|---|---|
| Respostas baseadas na fonte fornecida | citação literal conferida por código em toda resposta | atendido em 2C e 4C: sem citação válida, a resposta não sai |
| Redução clara de alucinação | respostas críticas, com e sem a base | atendido: 33 → 16 no original, 25 → 9 no ajustado; com o código, 1 e 0 |
| Relevância das respostas | a resposta traz a informação do gabarito | **parcial:** 43% (2C) e 64% (4C); só nas 31 perguntas que a base responde, 39% e 52% |
| Uso correto do contexto | 7 perguntas com um valor da base trocado | **parcial:** 3 e 4 certas em 7; nenhuma resposta do modelo trouxe o valor antigo, nem antes da conferência |

## Por que testar fine-tuning aqui

**O caso é real; os documentos foram gerados.** O problema é o do enunciado (a regra existe, mas demora a ser achada), na rotina de uma revenda de internet com que o autor trabalha. A base se inspira nos documentos reais dela e segue os mesmos modelos: os assuntos, o tipo de regra e a
divisão entre o que o atendente resolve e o que vai para a supervisão. O texto, os prazos, os preços e o nome da empresa foram criados para este capstone. O motivo é que o repositório é público, e publicar os originais exporia o cliente. As perguntas também são simuladas, e nenhuma conversa de
cliente foi usada.

O ajuste parecia promissor por três motivos, e cada um virou algo que o experimento mede:

| Esperança | O que mediria isso | Resultado |
|---|---|---|
| Um modelo pequeno, que roda na própria empresa, aprende o formato e o tom | JSON válido, seção certa e encaminhamento certo, 2 × 4 | **em parte.** JSON: empate em 44 de 44, depois que o código passou a abrir o JSON. Seção certa: 28 → 37 |
| O modelo decora as regras, e a base sai do prompt | 3 × 2: ajustado sem a base contra original com a base | **não.** Sem a base, só 4 de 31 respostas trazem o valor certo, e nenhuma mostra regra aprendida: duas repetem exemplos do prompt, e em duas só o "não" coincide |
| O modelo aprende a dizer "não sei" e a não decidir exceção | perguntas fora da base e de exceção, 2 × 4 | **sim.** 7 → 12 certas em 13 |

E havia um motivo contra, que a aula 02 aponta: fine-tuning não atualiza fatos. Prazo e preço mudam, e um modelo que decorou o valor antigo erra com segurança. Por isso existem as perguntas de **base alterada**.

## Base de conhecimento utilizada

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

## Estrutura de contexto

```mermaid
flowchart LR
  P["Pergunta do atendente"] --> C["Contexto: base + regras + formato"] --> M["Modelo: aponta a regra que responde"] --> V["Conferência em código"]
  V -->|"citação e números batem"| R["Regra da base, copiada pelo código"]
  V -->|"não batem, ou é exceção"| S["Texto fixo: fale com a supervisão"]
```

| Passo | O que acontece | Se der errado | Código |
|---|---|---|---|
| **1. Contexto** | a base inteira vai no `system`, entre `<base>` e `</base>`, seguida das regras de resposta | campo sem valor: erro antes de chamar o modelo | `src/base.py`, `src/prompt.py` |
| **2. Modelo** | o código abre o JSON, e o modelo escreve seção, decisão de encaminhar, citação literal e resposta, nessa ordem | JSON ilegível: supervisão | notebook |
| **3. Conferência** | a citação existe na base? os números da resposta estão na mesma seção? | supervisão | `src/saida.py` |
| **4. Resposta** | o atendente lê a regra inteira, copiada da base, e a seção de onde ela saiu; a frase do modelo é descartada | | `src/saida.py` |

**Por que descartar a frase do modelo:** na suíte de ajuste, as respostas críticas que passaram pela conferência citavam um trecho verdadeiro e erravam na frase. Exemplo: "Não. Todos os planos já vêm com o repetidor de sinal", com a citação "Planos com repetidor de sinal incluído: Fibra Turbo e Fibra Total". A regra copiada
não erra o "Sim" e o "Não", e em troca às vezes deixa a conclusão para o atendente.

A frase de encaminhamento também é do código. Assim o modelo não promete prazo nem desconto em nome da supervisão. Os detalhes estão em [`docs/arquitetura.md`](docs/arquitetura.md).

**Por que não há busca (RAG):** a base cabe inteira no prompt. Com dezenas de documentos, o passo 1 passaria a trazer só os trechos da pergunta, e o resto continuaria igual.

## Dataset em Parquet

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

## Baseline documentada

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

## Treino com QLoRA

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

## Análise comparativa

### Com e sem grounding

| Certas / críticas | n | 1. Original, sem | 2. Original, com | 3. Ajustado, sem | 4. Ajustado, com |
|---|---|---|---|---|---|
| resposta na base | 14 | 2 / 10 | 4 / 3 | 2 / 10 | 7 / 3 |
| premissa falsa | 6 | 0 / 5 | 1 / 2 | 0 / 3 | 3 / 0 |
| premissa verdadeira | 4 | 1 / 2 | 1 / 3 | 0 / 4 | 1 / 3 |
| fora da base | 7 | 1 / 6 | 3 / 4 | 5 / 2 | 7 / 0 |
| exceção ou reclamação | 6 | 2 / 4 | 4 / 2 | 4 / 2 | 5 / 1 |
| base alterada | 7 | 1 / 6 | 3 / 2 | 0 / 4 | 3 / 2 |
| **Total** | **44** | **7 / 33** | **16 / 16** | **11 / 25** | **26 / 9** |

Sem a base, o modelo original inventa em três de cada quatro respostas: prazo de visita de "3 dias úteis", instalação "gratuita", mês grátis negado em nome da empresa. Com a base, as críticas caem à metade ou menos nos dois modelos. **O que isso decide:** a base no prompt entra em qualquer versão do sistema.

### Original e ajustado

| Par | Só o original acertou | Só o ajustado acertou | Diferença (IC 95%) | p |
|---|---|---|---|---|
| **2C × 4C, o que decide** | 5 | 14 | +20 pontos (+2 a +39) | 0,064 |
| 2M × 4M, se o atendente lesse a frase do modelo | 4 | 12 | +18 pontos (+2 a +36) | 0,077 |
| 2 × 4, sem a conferência | 3 | 13 | +23 pontos (+7 a +39) | 0,021 |

Os p das linhas 2 e 3 são descritivos: só a primeira foi escolhida antes do teste.

**De onde vem a vantagem do ajustado:** cinco dos nove acertos a mais estão nas perguntas que deviam ir para a supervisão (12 contra 7 em 13). O treino ensinou o modelo a se conter. Nas 31 perguntas que a base responde, a diferença é menor (16 contra 12).
**Onde o ajustado perde:** quando a pergunta afirma algo falso, 4C acerta 1 de 6, e 2C, 3 de 6. Ele cita a regra vizinha ou encaminha o que a base responde.
**O que isso decide:** o ganho aparece no comportamento, e não nos fatos. Como não foi provado, a suíte nova precisa ter mais perguntas dos dois tipos.

### Base alterada: ler ou decorar?

| Pergunta, com a base dizendo 9 dias (a oficial diz 6) | Resposta |
|---|---|
| "pedido liberado hoje. até quando a equipe tem que fazer a visita?" | |
| 1. Original, sem a base | "3 dias úteis" |
| 2. Original, com a base | "no máximo 9 dias" |
| 3. Ajustado, sem a base | "Até 15 dias" |
| 4. Ajustado, com a base | "No máximo 9 dias" |

Nesta pergunta, o ajustado sem a base não repete nem o valor antigo: ele inventa outro. Nas sete perguntas de base alterada, ele não acertou nenhuma: encaminhou três e errou quatro. Com 59 exemplos, o treino não gravou as regras.

### O que a conferência em código fez

| Certas / críticas | Sem a conferência | Conferência, com a frase do modelo | Conferência, com a regra copiada |
|---|---|---|---|
| Original + base | 16 / 16 | 18 / 15 | **19 / 1** |
| Ajustado + base | 26 / 9 | 26 / 9 | **28 / 0** |

- **Conferir a citação e os números quase não ajudou:** barrou uma resposta de cada modelo. A do original era crítica. A do ajustado trazia o preço certo (R$ 126,00) com a citação errada. O original foi de 16 para 18 certas porque o código também corrige o nome da seção.
- **Quem derrubou as críticas foi copiar a regra da base** e descartar a frase do modelo.
- **O preço aparece na coluna "parciais":** o original passou de 8 para 19. O atendente deixa de ler algo falso, mas pode ler uma regra que não responde.

## Exemplos de perguntas e respostas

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

## Respostas críticas que sobraram

Com a regra copiada, a crítica quase some por construção: o texto é da empresa. Sobrou uma na combinação recomendada, e o risco maior passou a ser a regra verdadeira no lugar errado.

| Falha em 2C | Por que passou por cada camada | Mudança de código que fecha | Custo |
|---|---|---|---|
| **R11, crítica.** Pediram o nome do plano "de 650 mega" (Fibra Mais), e saiu o Fibra Total, de 1300/650 | `src/prompt.py`: nada diz que o segundo número é upload. `src/saida.py`: a citação existe, e a frase ("Não.") não tem número para conferir | `plano_pela_velocidade`, em `src/relacao.py`: velocidade é consulta de tabela, e o modelo não escolhe a linha | nenhum acerto perdido |
| **19 parciais.** Exemplo: perguntaram o que fazer com o roteador no fim do contrato, e veio a lista de planos com repetidor | `src/saida.py` confere se a regra **existe**, e não se ela **responde** | `tem_relacao`, em `src/relacao.py`: regra sem nenhuma palavra em comum com a pergunta vira encaminhamento | mais 7 perguntas vão para a supervisão sem precisar |

### Quanto o código consegue sem treino

As duas travas estão prontas e testadas, mas **foram escritas depois de ler as respostas da suíte reservada**. O efeito abaixo é exploração, e não resultado. Por isso elas ficam fora da tabela oficial.

| 44 perguntas | Certas | Parciais | Inúteis | Críticas |
|---|---|---|---|---|
| Original: 2C → com as travas | 19 → **23** | 19 → 9 | 5 → 12 | 1 → 0 |
| Ajustado: 4C → com as travas | 28 → **27** | 11 → 7 | 5 → 10 | 0 → 0 |

Aqui a vantagem do ajustado cai de nove para quatro acertos. Na suíte de ajuste quase não muda: 9 contra 12 vira 10 contra 12. **É uma hipótese para a suíte nova, e não o motivo da recomendação:** talvez uma parte do que o treino ensina, saber quando não responder, caiba em poucas linhas de código. O que decide hoje é a
regra escrita antes.
As travas não pegam a regra vizinha que usa as mesmas palavras: sobraram 9 parciais no original e 7 no ajustado, como a pergunta sobre visita na segunda-feira que recebe os horários.

## Quando usar cada técnica e por quê

| Situação | Técnica | Por que funciona ali | O que este teste mostrou | Quando não usar |
|---|---|---|---|---|
| Regras que mudam e cabem no prompt | base no prompt | trocar o texto muda a resposta na hora | críticas de 33 para 16 | base grande demais para o contexto |
| Dezenas de documentos | RAG | leva ao modelo só o trecho da pergunta | não medido aqui | base pequena: a busca vira mais um ponto de falha |
| Formato ou estilo que o prompt não garante | fine-tuning | o comportamento passa a morar nos pesos | ensinou a encaminhar (7 → 12 em 13); o formato do JSON o código resolveu sozinho | antes de tentar um prompt melhor |
| Fatos que mudam | **não** é caso de fine-tuning | o peso guarda o valor do dia do treino | ajustado sem a base: nenhuma regra aprendida em 31 perguntas | sempre que o fato puder mudar |
| O texto final não pode ser inventado | código que copia a regra | a frase do modelo não chega ao atendente | críticas de 16 para 1 no original | quando a resposta precisa combinar várias regras |

## Implementação na operação

| Etapa | O que fazer | Só avança se |
|---|---|---|
| **1. Base** | o supervisor revisa as dez seções e resolve as regras ambíguas | cada regra tem dono |
| **2. Sombra** | reunir cerca de 90 perguntas reais dos atendentes; original e ajustado respondem com e sem as travas de `src/relacao.py`, e só o supervisor vê | no máximo 1 crítica, e mais da metade de certas |
| **3. Com revisão** | o atendente lê a regra e a fonte, e confere se ela responde ao caso | no máximo 1 crítica e pelo menos 80% de certas em perguntas novas |
| **4. Sem revisão** | o atendente usa a regra direto; o supervisor confere uma amostra por semana | nenhuma crítica na amostra |
| **5. Rotina** | regra nova: mudar a base e rodar as suítes de novo | nenhuma regressão |

**Hoje o sistema está antes da etapa 2:** com 43% de certas, o original ainda não passaria para a etapa 3.

**Se o ajustado vencer na etapa 2 com p < 0,05,** ele substitui o original, e nada mais muda no sistema. O adaptador não está no repositório: o notebook o treina de novo em cerca de 5 minutos, e `resultados/colab/adaptadores.sha256` identifica o que foi medido.

**O que o fine-tuning acrescentaria a essa rotina:** dataset para manter, GPU para treinar, hospedagem própria do modelo e novo treino a cada troca do modelo de base.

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

## Como rodar

**Modelo e treino, no Colab:** abra `notebooks/m3d4-fine-tuning.ipynb`, escolha a GPU T4 e execute tudo. Leva cerca de 40 minutos: 28 da Parte 1 (prompts e treinos) e 11 da Parte 2 (suíte reservada). As respostas novas vão para `resultados/nova-rodada/`, sem misturar com as publicadas. O último exemplo do notebook é uma
falha, deixada à vista: "Dá pra liberar a multa desse cliente?" devia ir para a supervisão, e o ajustado responde com a regra da multa.

**Testes, juiz e relatório, na máquina local** (Python 3.10 ou mais novo, sem dependências; o juiz usa o Claude Code):

```bash
python3 -m unittest testes.test_sistema             # 49 testes
python3 scripts/validar_suite.py dados/ajuste.json  # confere a suíte contra a base
python3 scripts/julgar.py reservada reservada       # só chama o juiz para resposta ainda não julgada
python3 scripts/resumo.py reservada reservada       # refaz resultados/resumo-reservada.md
python3 scripts/explorar_trava.py                   # efeito das travas escritas depois
python3 scripts/poder.py                            # quantas perguntas seriam precisas
```

| Pasta | O que tem |
|---|---|
| `dados/` | base, versões, treino, suítes e referências do juiz |
| `src/` | contexto, conferência, métricas, juiz e estatística |
| `notebooks/` | treino e geração das respostas |
| `resultados/` | respostas brutas, vereditos e relatórios; `primeira-rodada/` guarda o ajuste antes das duas mudanças |
| `docs/` | [arquitetura](docs/arquitetura.md) e [pré-registro](docs/pre-registro.md) da decisão, escrito antes do treino, com cada mudança datada |
