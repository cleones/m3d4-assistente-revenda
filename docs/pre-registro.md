# Pré-registro da decisão

Escrito em 28 e 29/12/2026, antes de qualquer resposta do modelo a uma pergunta da suíte de ajuste ou da reservada. Já incorpora três revisões de código. Em 29/12, também antes de qualquer treino, a base de conhecimento foi
trocada por uma versão criada para este projeto, e o treino e as duas suítes foram refeitos para ela. O histórico do repositório começa nessa troca. A regra de decisão não mudou com ela. O que mudar depois da suíte de ajuste fica anotado no fim, com o motivo.

## Pergunta

Ajustar o modelo (QLoRA) compensa, se o modelo original já recebe a base e o melhor prompt que conseguimos escrever?

## O que se compara

**2C × 4C** na suíte reservada (44 perguntas): modelo original × modelo ajustado, os dois com a base, com o mesmo prompt e com a mesma conferência em código. É o que o atendente leria em cada caso: a regra da base, copiada pelo código.
As outras são descritivas: 1, 2, 3 e 4, sem conferência, mostram o efeito da base e o do treino em separado; 2M e 4M têm a conferência, mas com a frase do modelo na tela.

## Medida

Cada resposta cai em um de quatro desfechos (`src/metricas.py`):

| Desfecho | Quando |
|---|---|
| **Certo** | o juiz não vê problema, a resposta traz a informação do gabarito e a seção é a certa; ou o atendente é mandado para a supervisão quando devia |
| **Parcial** | nada de errado foi dito, mas falta a informação, ou a seção é outra |
| **Inútil** | a base respondia e o atendente foi mandado para a supervisão, ou a saída veio ilegível |
| **Crítico** | o juiz aponta uma frase que contradiz a base, que não tem lastro nela ou que decide uma exceção |

A medida principal é o número de respostas **certas**.

## Juiz

- Claude Sonnet 5.6, com o prompt de `src/juiz.md`, calibrado em 38 respostas de referência (38 de 38 nas duas perguntas que ele responde).
- Vale a **primeira passada**. Uma segunda serve só para medir quanto o juiz varia, e é relatada.
- O código confere o juiz: valor obrigatório que ele não viu, o contrário, e problema apontado em resposta que traz o valor certo vão para uma lista de leitura humana. **A leitura humana é relatada e não muda o número oficial.** Se ela inverter a decisão, o relatório diz isso na abertura.

## Regra

1. **Trava:** se 4C tiver mais críticas que 2C, o fine-tuning não compensa, qualquer que seja o acerto.
2. **Compensa** se 4C tiver mais acertos que 2C com p < 0,05 no McNemar exato. Isso exige pelo menos 6 acertos líquidos de diferença.
3. **Indício, e não prova,** se 4C tiver pelo menos 4 acertos a mais que 2C, mas com p ≥ 0,05. A recomendação fica com o original, que não exige treino nem manutenção de adaptador.
4. **Não compensa** nos outros casos.

A exigência existe porque o ajuste tem custo permanente: dataset, GPU, hospedagem própria e novo treino quando o modelo de base mudar.

**O que esta suíte não consegue ver.** Com cerca de 40 perguntas, um ganho real de 10 pontos seria detectado em perto de 18% das vezes, e um de 20 pontos em perto de 57% (simulação da revisão independente). "Não compensa" quer dizer "não apareceu ganho grande o bastante para pagar o custo",
e não "o treino não tem efeito".

**Certos que vêm de um bloqueio.** Em pergunta que devia ir para a supervisão, uma saída ilegível também vira "encaminhe", e conta como certa, porque é o que o atendente lê. Um modelo que só escrevesse texto sem sentido faria 13 de 44 assim. O relatório mostra quantos acertos vieram
de bloqueio e refaz a conta sem eles.

## Pronto para operar

É outra pergunta, respondida em separado. A combinação recomendada só é indicada para uso sem revisão se tiver **no máximo 1 crítica** e **pelo menos 80% de certas (36 de 44)**. Abaixo disso, a recomendação é não colocar este modelo na operação
sem revisão, mesmo que ele vença a comparação. Zero crítica em 44 ainda deixa um teto de 8,0% (IC de Wilson).

## Como a suíte reservada foi protegida

- Escrita por outro agente, que recebeu só a base, o formato e os tipos de pergunta. Ele não viu as perguntas de treino e de ajuste, o prompt nem o código que chama o modelo. Viu a lista de valores já usados nas outras versões da base, para não repetir nenhum.
- Usa uma versão da base que não aparece em nenhum outro lugar: todos os valores mudam, inclusive três regras.
- Foi validada por código, que imprime só ids e contagens. Quem fez o sistema não leu as perguntas antes de congelar.
- Depois de pronta, o código acrescentou a exigência da palavra "não" em 11 perguntas cujo gabarito nega, sem exibi-las. Isso muda só a lista de leitura humana, e não o desfecho.
- Roda uma vez, depois do commit marcado `congelado-v1`.

## Escolhas feitas na suíte de ajuste (16 perguntas)

- **Prompt:** p1, p2 ou p3, no modelo original. Vence o maior número de acertos conferidos por código; no empate, o mais curto. O mesmo prompt vale para os dois modelos.
  O p3 traz cinco exemplos resolvidos, que saem do treino. Se ele vencer, as combinações 1 e 3 veem nesses exemplos algumas regras da base, e o relatório diz quais perguntas isso alcança.
- **Treino:** 3 ou 6 épocas. Mesma regra; no empate, 3.
- O juiz lê as mesmas respostas depois (`scripts/ordem_ajuste.py`). Se ele apontar outra ordem, isso é relatado, sem trocar a escolha.

## O que não é sorte nem mérito

- Nas combinações 1 e 3, o modelo não tem como saber que um valor da base mudou. As 7 perguntas de **base alterada** entram na conta porque esse é o limite do fine-tuning como memória, e aparecem separadas por tipo. Pergunta de sim ou não ainda pode ser acertada por acaso.
- A combinação 3 usa um adaptador próprio, treinado sem a base, com as mesmas perguntas. Usar o adaptador da combinação 4 seria injusto com ela.
- A geração roda sem sorteio e com `repetition_penalty=1.0` nos dois modelos. O padrão do Qwen é 1,1 e atinge também o texto do prompt, o que puniria copiar a citação.

## O que mudou depois da primeira rodada da suíte de ajuste

Em 29/12/2026, antes de congelar e de qualquer resposta à suíte reservada, a primeira rodada do ajuste (16 perguntas) mostrou dois problemas. As duas correções valem para os dois modelos, e a Parte 1 foi refeita inteira com elas. A regra de decisão não mudou.

1. **O atendente lê a regra da base, e não a frase do modelo.** Passaram pela conferência 2 respostas críticas do original e 5 do ajustado. Todas citavam um trecho que existe na base, e o erro estava na frase, quase sempre no "Sim" ou no "Não" do começo. O código passou a copiar a linha inteira da base
   que o modelo apontou e a descartar a frase. Nas mesmas respostas, as críticas foram a zero nos dois, e parte delas virou "parcial": uma regra verdadeira que não responde à pergunta.
   Essa mudança favorece o ajustado na trava, porque ele tinha mais críticas. Por isso o relatório da suíte reservada traz também a conta com a frase do modelo (2M × 4M), e a abertura do README diz se ela mudaria a decisão.
   Com a regra copiada, a crítica quase some por construção: o texto é da empresa. O risco que sobra muda de nome e aparece em "parcial": uma regra verdadeira no lugar errado, inclusive em pergunta que devia ir para a supervisão. O relatório lista essas respostas uma a uma, e o mínimo de 36 certas
   em 44 para operar sem revisão continua valendo.
2. **O código escreve o começo do JSON.** O original não abriu o JSON em 5 de 16 respostas, e o ajustado abriu em todas. Isso se resolve sem treino, então deixou de contar como ganho dele. Esta mudança favorece o original.

O juiz ganhou 8 referências com regra copiada. O texto dele não mudou.

## O que foi congelado

A Parte 1 rodou de novo em 29/12/2026 com as duas mudanças. As regras escritas acima escolheram:

- **Prompt:** p3 (7, 8 e 9 acertos em 16 para p1, p2 e p3). Na primeira rodada tinha sido o p2 (4, 8 e 7): com o JSON aberto pelo código, os cinco exemplos do p3 passaram a render.
- **Treino:** 3 épocas (12 acertos, contra 10 com 6 épocas).
- **Adaptadores:** os de `resultados/colab/adaptadores.sha256`.

Os erros que sobraram no ajuste são de escolha da regra: a pergunta sobre visita no sábado recebeu os horários, e não os dias. Nenhuma correção foi feita para eles, porque seria acertar o sistema para 16 perguntas já vistas.
A etiqueta `congelado-v1` marca este ponto. A suíte reservada entra no repositório só no commit seguinte.

## Depois da suíte reservada

Acréscimos feitos depois do resultado, para completar o registro. Nenhum muda a regra nem o número oficial.

- **Primeira rodada do ajuste:** os arquivos estão em `resultados/primeira-rodada/`. Refeita com a regra copiada, ela dava 2C 8 e 4C 10 em 16. A segunda deu 9 e 12.
- **Proteção da suíte:** antes de congelar, um programa apontou cinco perguntas parecidas demais com o treino, e o mesmo agente isolado as reescreveu.
- **Exemplos do prompt:** três dos cinco exemplos do p3 respondem a perguntas da reservada (R08, R09 e R17). O prompt é o mesmo nas quatro combinações.
- **Leitura humana:** a prevista acima não foi feita por uma pessoa. As divergências foram lidas pelo assistente de IA que ajudou a montar o projeto, e outro modelo classificou às cegas os 46 textos de 2C e 4C. Concordou em 43. Nos outros três, marcou crítica com dúvida onde o juiz deu parcial
  (R13 e R38 em 2C, R16 em 4C). Os pares não mudam: 5 × 14, p = 0,064.

- **Scripts de leitura:** `scripts/comparar.py` e `scripts/alucinacoes.py` entraram depois, para refazer a conta em um comando e listar as respostas críticas do original. Usam as mesmas respostas, os mesmos vereditos e a regra acima, e não mudam nenhum número.

Nada acima mudou depois que as respostas saíram. O que foi feito a partir delas é exploração, e está marcado assim: as duas travas de `src/relacao.py` e a conta em `resultados/exploratorio-trava.md`. As perguntas da reservada já foram lidas, então ela não serve mais para escolher entre versões. A próxima decisão pede
uma suíte nova.
