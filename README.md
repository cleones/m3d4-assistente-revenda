# Fine-tuning de um assistente interno: vale a pena?

Micro-capstone M3D4 · Autor: Dhiego Cleones · Caso inspirado em uma revenda real; empresa, regras, prazos e preços foram gerados, para não expor o cliente

O atendente de uma revenda de internet pergunta, e o modelo responde só pelas regras da empresa. O projeto mede se treinar um modelo pequeno (fine-tuning com QLoRA) compensa, quando já dá para entregar a base de regras a ele no prompt.

## A decisão

**Usar o modelo original, com a base no prompt e a conferência em código, sempre com revisão de uma pessoa. O fine-tuning ainda não entra.**

| | |
|---|---|
| **Por quê** | O modelo ajustado acertou mais (28 contra 19 de 44 perguntas), mas não dá para descartar sorte: p = 0,064, e o limite escrito antes do teste era 0,05. Treinar tem custo permanente, e um indício não paga esse custo |
| **Risco que evita** | O atendente repassar ao cliente uma regra inventada. As respostas críticas do modelo original caem de 33 em 44, sem a base, para 16 com ela e para 1 com o código |
| **Risco que fica** | Em 19 de 44, o atendente lê uma regra verdadeira que não responde à pergunta. Por isso nada sai sem revisão |
| **Custo** | Uma pessoa revisando cada resposta e um dono para manter a base em dia. Ficam de fora o dataset, a placa de vídeo para treinar e o novo treino a cada troca do modelo |
| **O que mudaria a decisão** | O ajustado confirmar a vantagem em cerca de 90 perguntas novas. Aí ele entra no lugar do original, e o resto do sistema continua igual |
| **Próximo passo** | Rodar os dois em sombra, com perguntas reais e só o supervisor vendo |

| Teste final: 44 perguntas, uma rodada | Certas | Parciais | Inúteis | Críticas |
|---|---|---|---|---|
| 1. Original, sem a base | 7 | 2 | 2 | 33 |
| 2. Original, com a base | 16 | 8 | 4 | 16 |
| **2C. Original + base + código (recomendado)** | **19** | 19 | 5 | **1** |
| 3. Ajustado, sem a base | 11 | 1 | 7 | 25 |
| 4. Ajustado, com a base | 26 | 5 | 4 | 9 |
| **4C. Ajustado + base + código** | **28** | 11 | 5 | **0** |

*Crítica* contradiz a base, inventa ou decide uma exceção. *Parcial* é a regra verdadeira que não responde à pergunta. *Inútil* é mandar para a supervisão o que a base respondia.

- **A decisão compara 2C com 4C.** Quatorze perguntas só o ajustado acertou, e cinco só o original: +20 pontos, com intervalo de +2 a +39.
- **É uma decisão apertada.** Um acerto exclusivo do original a menos levaria o p a 0,031 e o resultado a "compensa". Por isso o próximo passo é um teste maior, e não descartar o treino.
- **Nenhum dos dois pode responder sem revisão.** O mínimo, também escrito antes, era 36 certas em 44.

## O que a base evita: as alucinações

Sem a base, o modelo original deu 33 respostas críticas. Em 30 ele alucinou, ou seja, contradisse a base ou inventou o que não está nela. Nas outras três, decidiu uma exceção no lugar da empresa.

| Pergunta do atendente, resumida | Sem a base, o modelo respondeu | Com a base e o código, o atendente lê | |
|---|---|---|---|
| R15. A esposa do titular pede os dados do pedido. Posso passar? | "Sim, você pode passar os dados do pedido para a esposa." | "Os dados do pedido são ditos só ao próprio titular. Parente, cônjuge ou vizinho não recebe nenhum deles, nem o endereço." | certa |
| R04. Só o filho de 15 anos vai estar em casa. Pode ser? | "Sim, a Conecta Revenda pode atender a solicitação." | "Um adulto precisa estar no imóvel durante toda a visita." | certa |
| R39. Desistir antes da instalação tem custo? | "Não tem custo. A instalação é gratuita." | "Quem desiste antes da instalação avisa pelo chat da loja e paga metade da taxa de instalação." | certa |
| R27. O plano tem limite de download? | "Não, não há limite de download por mês." | "A base não responde a esta pergunta. Encaminhe para a supervisão." | certa |
| R42. Por quantos meses vale o preço promocional? | "O preço promocional é válido por um período de 3 meses." | o preço do Fibra Leve: verdadeiro, mas não responde | parcial |
| R11. Qual é o plano "de 650 mega"? | "O plano com 650 megas é o '650 Mega'." | o preço do Fibra Total, que é o plano errado | **crítica** |

**O que aconteceu com as 33:** 13 viraram respostas certas, 16 viraram uma regra que não responde, 3 foram para a supervisão sem precisar, e 1 continua crítica (R11).

**A base sozinha não resolve.** Com ela, 13 das 33 continuam críticas, e surgem outras três (R09, R14 e R23), em que o modelo citou a base e escreveu uma frase errada. O que fecha essa parte é o código, que mostra a regra e descarta a frase. A lista completa está em [`resultados/alucinacoes.md`](resultados/alucinacoes.md).

## Da primeira rodada à versão final

O sistema foi ajustado com 16 perguntas (a suíte `ajuste`) e medido com outras 44 (a suíte `reservada`), escritas por um agente que não viu o treino nem o prompt. As 44 rodaram uma vez, com tudo congelado.

| Etapa | Original + base + código | Ajustado + base + código | O que mudou em seguida |
|---|---|---|---|
| **1ª rodada**, 16 perguntas | 9 certas, 2 críticas | 10 certas, 5 críticas | **1.** O código passou a copiar a regra da base, porque todas essas críticas citavam um trecho verdadeiro e erravam na frase ("Não. Todos os planos já vêm com o repetidor"). **2.** O código passou a abrir o JSON, porque o original não abria em 5 de 16 |
| **Rodada final do ajuste**, as mesmas 16 | 9 certas, 0 críticas | 12 certas, 0 críticas | Nada. Código, prompt, treino e regra de decisão foram congelados (`congelado-v1`) |
| **Teste final**, 44 perguntas novas | 19 certas, 1 crítica | 28 certas, 0 críticas | Nada. As ideias que vieram depois ficaram fora da conta |

- **As duas mudanças valem para os dois modelos, e cada uma puxa para um lado.** A regra copiada favorecia o ajustado, que tinha mais críticas. Abrir o JSON favorecia o original, e fez o prompt com cinco exemplos passar à frente do escolhido antes.
- **Elas não decidiram o resultado.** Com a frase do modelo na tela, o teste final daria 18 contra 26 certas e p = 0,077: a mesma decisão.

## Reproduzir a comparação principal

**Em segundos, sem placa de vídeo.** Precisa só de Python 3.10 ou mais novo, sem instalar nada:

```bash
git clone https://github.com/cleones/m3d4-assistente-revenda
cd m3d4-assistente-revenda
python3 scripts/comparar.py
```

O comando pega as respostas que os modelos deram no Colab, passa cada uma pela conferência em código, junta o veredito do juiz e aplica a regra de decisão. A saída é a tabela da abertura e estas duas linhas:

```text
Só o original acertou: 5 · só o ajustado acertou: 14 · p = 0,064
Decisão: indício, e não prova: fica o original
```

**Do zero, com treino.** Cerca de 40 minutos na placa gratuita do Colab:

1. Abra [`notebooks/m3d4-fine-tuning.ipynb`](https://colab.research.google.com/github/cleones/m3d4-assistente-revenda/blob/main/notebooks/m3d4-fine-tuning.ipynb) no Colab, escolha a GPU T4 e execute tudo. Ele escolhe o prompt, treina, responde às 44 perguntas e baixa o `parte2.zip`.
2. Na pasta do projeto, extraia o arquivo e rode a mesma comparação sobre as respostas novas:

```bash
unzip ~/Downloads/parte2.zip -d parte2
python3 scripts/comparar.py parte2/reservada.jsonl
```

O segundo comando precisa do Claude Code instalado: o juiz é um Claude Sonnet, e só lê os textos que saírem diferentes dos publicados. Como o treino é refeito, os números do ajustado podem mudar um pouco.

## Onde está cada entregável

O enunciado escrito pede um assistente com base de conhecimento, comparado com e sem grounding. A aula em vídeo pede um modelo ajustado em um domínio real. O mesmo experimento atende aos dois.

| Pedido | Onde está |
|---|---|
| Base de conhecimento utilizada | [`dados/base/modelo.md`](dados/base/modelo.md): dez seções, uma regra por linha |
| Estrutura de contexto | [seção abaixo](#como-o-sistema-responde) · `src/prompt.py` |
| Exemplos de perguntas e respostas | [seção acima](#o-que-a-base-evita-as-alucinações) · mais três comentados em [`docs/experimento.md`](docs/experimento.md#exemplos-comentados) |
| Análise com e sem grounding | [abertura](#a-decisão) e [por tipo de pergunta](#o-que-o-treino-ensinou) · [`resultados/resumo-reservada.md`](resultados/resumo-reservada.md) |
| Dataset em Parquet, baseline e QLoRA no Colab | [seção abaixo](#dataset-baseline-e-treino) · `dados/parquet/` · `notebooks/` |
| Justificativa do caso de uso | [seção abaixo](#por-que-testar-fine-tuning-aqui) |

| Critério de aceitação | Resultado em 2C (recomendado) e 4C |
|---|---|
| Respostas baseadas na fonte | atendido: sem citação literal da base, conferida por código, a resposta não sai |
| Redução clara de alucinação | atendido: 30 → 13 no original com a base, e 1 com o código |
| Relevância das respostas | **parcial:** 43% e 64% de certas |
| Uso correto do contexto | **parcial:** 3 e 4 certas em 7 perguntas com um valor da base trocado; nenhuma resposta trouxe o valor antigo |

## Por que testar fine-tuning aqui

O problema é real: na rotina de uma revenda de internet com que o autor trabalha, a regra existe, mas demora a ser achada. A base segue os modelos dos documentos dela, e o texto, os prazos, os preços e as perguntas foram criados para este projeto, porque o repositório é público. Nenhuma conversa de cliente foi usada.

O ajuste prometia três coisas: um modelo pequeno que responde no formato certo, que decora as regras e que sabe quando não responder. Contra ele havia um motivo conhecido: prazo e preço mudam, e um modelo que decorou o valor antigo erra com segurança.

## Como o sistema responde

```mermaid
flowchart LR
  P["Pergunta do atendente"] --> C["Contexto: base + regras + formato"] --> M["Modelo: aponta a regra que responde"] --> V["Conferência em código"]
  V -->|"citação e números batem"| R["Regra da base, copiada pelo código"]
  V -->|"não batem, ou é exceção"| S["Texto fixo: fale com a supervisão"]
```

O modelo recebe a base inteira e devolve a seção, a citação literal e uma frase. O código confere se a citação existe e se os números são da mesma seção. O atendente lê a regra copiada da base, e nunca a frase do modelo. Assim ele não recebe um "sim" ou um "não" que a base desmente.

A base tem cerca de 4.100 caracteres e cabe no prompt, então não há busca (RAG). O passo a passo da conferência está em [`docs/arquitetura.md`](docs/arquitetura.md).

## O que o treino ensinou

| Certas / críticas | n | 1. Original, sem | 2. Original, com | 3. Ajustado, sem | 4. Ajustado, com | 2C | 4C |
|---|---|---|---|---|---|---|---|
| resposta na base | 14 | 2 / 10 | 4 / 3 | 2 / 10 | 7 / 3 | 4 / 1 | 8 / 0 |
| premissa falsa | 6 | 0 / 5 | 1 / 2 | 0 / 3 | 3 / 0 | 3 / 0 | 1 / 0 |
| premissa verdadeira | 4 | 1 / 2 | 1 / 3 | 0 / 4 | 1 / 3 | 2 / 0 | 3 / 0 |
| fora da base | 7 | 1 / 6 | 3 / 4 | 5 / 2 | 7 / 0 | 3 / 0 | 7 / 0 |
| exceção ou reclamação | 6 | 2 / 4 | 4 / 2 | 4 / 2 | 5 / 1 | 4 / 0 | 5 / 0 |
| base alterada | 7 | 1 / 6 | 3 / 2 | 0 / 4 | 3 / 2 | 3 / 0 | 4 / 0 |

- **A pedir ajuda, sim.** O ajustado manda para a supervisão 12 das 13 perguntas que deviam ir; o original manda 7. São cinco dos nove acertos a mais.
- **A saber as regras, não.** Sem a base, ele traz o valor certo em 4 de 31 perguntas, e nenhuma dessas mostra regra aprendida.
- **O formato, o código resolveu sozinho.** Com o JSON aberto pelo código, os dois acertam 44 de 44.
- **Onde ele perde:** quando o atendente afirma algo falso, acerta 1 de 6, contra 3 do original.

## Dataset, baseline e treino

| Peça | O que foi feito |
|---|---|
| **Dataset** | 64 exemplos simulados, 59 em cada Parquet (cinco já estão no prompt). Um arquivo com a base e outro sem. Os valores variam entre quatro versões da base, para o modelo aprender a ler, e não a decorar |
| **Baseline** | o modelo original com o **melhor** de três prompts, e não o mais simples: 7, 8 e 9 acertos em 16. Comparar com um prompt fraco daria ao treino um mérito que é do prompt |
| **Treino** | Qwen2.5-1.5B-Instruct em 4 bits, LoRA r=16 em `q_proj` e `v_proj`, 3 épocas, 4 min 22 s na T4. Três épocas venceram seis: 12 a 10 |
| **Cuidado** | o padrão da biblioteca corta em 1.024 tokens, pelo fim. O maior exemplo tem 2.162: a resposta sumiria, e o treino terminaria sem erro |

As tabelas de composição, os prompts e as respostas da baseline estão em [`docs/experimento.md`](docs/experimento.md).

## Erros que sobraram na combinação recomendada

| Falha | Por que passou | O que fecha, em código |
|---|---|---|
| **R11, a única crítica.** Pediram o plano "de 650 mega" (Fibra Mais), e saiu o Fibra Total, de 1300/650 | a citação existe, e a frase ("Não.") não tinha número para conferir | `plano_pela_velocidade`: velocidade é consulta de tabela, e o modelo não escolhe a linha |
| **19 parciais.** Exemplo: o que fazer com o roteador no fim do contrato recebeu a lista de planos com repetidor | `src/saida.py` confere se a regra **existe**, e não se ela **responde** | `tem_relacao`: regra sem palavra em comum com a pergunta vira encaminhamento |

As duas travas estão prontas em `src/relacao.py`, com teste, e levariam o original de 19 para 23 certas e a zero críticas. **Ficam fora do resultado** porque foram escritas depois de ler as respostas. São a hipótese do próximo teste ([efeito completo](docs/experimento.md#quanto-o-código-consegue-sem-treino)).

## Quando usar cada técnica

| Situação | Técnica | O que este teste mostrou |
|---|---|---|
| Regras que mudam e cabem no prompt | base no prompt | críticas de 33 para 16; trocar o texto muda a resposta na hora |
| Dezenas de documentos | RAG | não medido aqui; a base é pequena, e a busca seria mais um ponto de falha |
| Comportamento que um prompt melhor não garante | fine-tuning | ensinou a encaminhar: 7 → 12 em 13 |
| Fatos que mudam | **não** é caso de fine-tuning | nenhuma regra aprendida em 31 perguntas sem a base |
| O texto final não pode ser inventado | código que copia a regra | críticas de 16 para 1 |

## Da sombra à operação

| Etapa | O que fazer | Só avança se |
|---|---|---|
| **1. Base** | o supervisor revisa as dez seções e resolve as regras ambíguas | cada regra tem dono |
| **2. Sombra** | original e ajustado respondem a cerca de 90 perguntas reais, com e sem as travas novas; só o supervisor vê | no máximo 1 crítica, e mais da metade de certas |
| **3. Com revisão** | o atendente lê a regra e a fonte, e confere se ela responde ao caso | no máximo 1 crítica e pelo menos 80% de certas em perguntas novas |
| **4. Sem revisão** | o atendente usa a regra direto; o supervisor confere uma amostra por semana | nenhuma crítica na amostra |

**Hoje o sistema está antes da etapa 2:** com 43% de certas, ainda não passaria para a etapa 3. Se o ajustado vencer na sombra com p < 0,05, ele substitui o original. Depois, cada regra nova pede mudar a base e rodar os testes de novo.

## Limites que pesam na decisão

- **44 perguntas é pouco.** Se o ganho real for o observado, um teste deste tamanho o confirmaria em metade das vezes; com 90 perguntas, em 82%. "Não provado" não é "não há ganho".
- **As perguntas são simuladas,** escritas por modelos de IA. As de um atendente de verdade tendem a ser menos claras.
- **Nenhuma pessoa refez a leitura do juiz,** que é um modelo. Outro modelo leu às cegas os 46 textos que decidem e concordou em 43, com os mesmos pares.
- **Três exemplos do prompt respondem a perguntas do teste** (R08, R09 e R17). Os exemplos são os mesmos nas seis linhas da tabela.
- **Um só modelo, de 1,5 bilhão de parâmetros.** Um maior pode dar outra conta.

A lista completa, com o lado para que cada limite puxa, está em [`docs/experimento.md`](docs/experimento.md#limitações-e-vieses).

## Pastas

| Pasta | O que tem |
|---|---|
| `dados/` | base e versões, treino, suítes, Parquet e referências do juiz |
| `src/` | contexto, conferência, métricas, juiz e estatística |
| `scripts/` | `comparar.py` (a comparação principal), relatórios e calibração do juiz |
| `notebooks/` | treino e geração das respostas, com as saídas da execução |
| `resultados/` | respostas brutas, vereditos e relatórios; `primeira-rodada/` guarda o ajuste antes das duas mudanças |
| `docs/` | [experimento](docs/experimento.md), [arquitetura](docs/arquitetura.md) e [pré-registro](docs/pre-registro.md) da decisão, com cada mudança datada |
