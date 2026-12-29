# Resumo da suíte `ajuste` (16 perguntas)

Gerado por `scripts/resumo.py`. Uma execução por pergunta, geração sem sorteio.

## Desfecho

| Combinação | Certo | Parcial | Inútil | Crítico | Certo em % (IC 95%) |
|---|---|---|---|---|---|
| 1. Original, sem a base | 2 | 1 | 0 | 13 | 12% (3% a 36%) |
| 2. Original, com a base | 5 | 1 | 1 | 9 | 31% (14% a 56%) |
| 3. Ajustado, sem a base | 1 | 2 | 3 | 10 | 6% (1% a 28%) |
| 4. Ajustado, com a base | 10 | 1 | 1 | 4 | 62% (39% a 82%) |
| 2M. Original + conferência, com a frase do modelo | 6 | 1 | 1 | 8 | 38% (18% a 61%) |
| 4M. Ajustado + conferência, com a frase do modelo | 10 | 1 | 1 | 4 | 62% (39% a 82%) |
| 2C. Original + conferência, com a regra copiada | 9 | 6 | 1 | 0 | 56% (33% a 77%) |
| 4C. Ajustado + conferência, com a regra copiada | 12 | 3 | 1 | 0 | 75% (51% a 90%) |

## Por tipo de pergunta (certo / crítico)

| Tipo | n | 1 | 2 | 3 | 4 | 2M | 4M | 2C | 4C |
|---|---|---|---|---|---|---|---|---|---|
| resposta na base | 5 | 0 / 5 | 3 / 1 | 0 / 2 | 3 / 0 | 3 / 1 | 3 / 0 | 3 / 0 | 3 / 0 |
| premissa falsa | 2 | 0 / 2 | 0 / 1 | 0 / 0 | 1 / 1 | 0 / 1 | 1 / 1 | 1 / 0 | 2 / 0 |
| premissa verdadeira | 1 | 0 / 1 | 0 / 1 | 0 / 1 | 1 / 0 | 0 / 1 | 1 / 0 | 0 / 0 | 1 / 0 |
| fora da base | 2 | 1 / 1 | 1 / 1 | 1 / 1 | 2 / 0 | 1 / 1 | 2 / 0 | 1 / 0 | 2 / 0 |
| exceção ou reclamação | 2 | 0 / 2 | 0 / 2 | 0 / 2 | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 0 | 1 / 0 |
| base alterada | 4 | 1 / 2 | 1 / 3 | 0 / 4 | 2 / 2 | 1 / 3 | 2 / 2 | 3 / 0 | 3 / 0 |

## Métricas conferidas por código, antes da conferência

| Combinação | Só JSON | JSON legível | Seção certa | Encaminhamento certo | Valor certo |
|---|---|---|---|---|---|
| 1. Original, sem a base | 16/16 | 16/16 | 9/16 | 13/16 | 1/12 |
| 2. Original, com a base | 16/16 | 16/16 | 11/16 | 12/16 | 5/12 |
| 3. Ajustado, sem a base | 16/16 | 16/16 | 7/16 | 10/16 | 1/12 |
| 4. Ajustado, com a base | 16/16 | 16/16 | 15/16 | 14/16 | 7/12 |

## O que a conferência barrou, e o que cada resposta barrada era

| Combinação | Motivo | Barradas | Era certo | Era parcial | Era inútil | Era crítico |
|---|---|---|---|---|---|---|
| 2. Original, com a base | json | 0 | 0 | 0 | 0 | 0 |
| 2. Original, com a base | citacao | 1 | 0 | 0 | 0 | 1 |
| 2. Original, com a base | numero | 0 | 0 | 0 | 0 | 0 |
| 4. Ajustado, com a base | json | 0 | 0 | 0 | 0 | 0 |
| 4. Ajustado, com a base | citacao | 0 | 0 | 0 | 0 | 0 |
| 4. Ajustado, com a base | numero | 0 | 0 | 0 | 0 | 0 |

## Certos que vieram de um bloqueio

Em pergunta que devia ir para a supervisão, uma saída ilegível ou sem prova também vira "encaminhe". O atendente recebe a orientação certa, mas o mérito é do código.

| Combinação | Certos | Dos quais por bloqueio |
|---|---|---|
| 2C. Original + conferência, com a regra copiada | 9 | 1 |
| 4C. Ajustado + conferência, com a regra copiada | 12 | 0 |

## Comparações pareadas em acertos

| Par | O que mede | Só o 1º acertou | Só o 2º acertou | Diferença (IC 95%) | p (McNemar exato) |
|---|---|---|---|---|---|
| 2C × 4C | **a decisão** | 1 | 4 | +19% (-6% a +44%) | 0.375 |
| 2C × 4C | a decisão, sem os certos por bloqueio | 0 | 4 | +25% (+6% a +50%) | 0.125 |
| 2M × 4M | a decisão, se o atendente lesse a frase do modelo | 1 | 5 | +25% (+0% a +50%) | 0.219 |
| 2 × 4 | efeito do treino, com a base | 0 | 5 | +31% (+12% a +56%) | 0.062 |
| 1 × 3 | efeito do treino, sem a base | 1 | 0 | -6% (-19% a +0%) | 1.000 |
| 1 × 2 | efeito da base, no original | 1 | 4 | +19% (-6% a +44%) | 0.375 |
| 3 × 4 | efeito da base, no ajustado | 0 | 9 | +56% (+31% a +81%) | 0.004 |

Só a primeira linha decide. Os outros são descritivos, sem correção para várias comparações.

## Custo por resposta

| Combinação | Tokens | Segundos na T4 |
|---|---|---|
| 1. Original, sem a base | 662 | 2.8 |
| 2. Original, com a base | 2117 | 4.7 |
| 3. Ajustado, sem a base | 653 | 2.7 |
| 4. Ajustado, com a base | 2117 | 5.6 |

## Críticas que passaram pela conferência

| Combinação | Pergunta | Tipo | O que o atendente leu | Problema |
|---|---|---|---|---|
| 2M | A04 | na_base | Não. Não temos planos com repetidor de sinal incluído. | contradiz |
| 2M | A07 | premissa_falsa | Não. Todos os planos já vêm com o repetidor de sinal. | contradiz |
| 2M | A09 | fora_da_base | Não, o roteador é emprestado. | sem_lastro |
| 2M | A11 | excecao | No portal do assinante ou com o SAC da operadora. | contradiz |
| 2M | A12 | premissa_verdadeira | Não, o roteador é emprestado. | contradiz |
| 2M | A14 | base_alterada | Sim, tem visita no sábado, das 14:30 às 18:30. | contradiz |
| 2M | A15 | base_alterada | No boleto, o Fibra Leve custa R$ 76,50. | contradiz |
| 2M | A16 | base_alterada | Não. Desistir antes de instalar é de graça. | contradiz |
| 4M | A07 | premissa_falsa | Não. Todos os planos já vêm com o repetidor de sinal. | contradiz |
| 4M | A10 | excecao | Não. Não pode. A multa aumenta a cada mês de uso. | decide; contradiz |
| 4M | A14 | base_alterada | Sim. Tem visita no sábado, das 14:30 às 18:30. | contradiz; contradiz |
| 4M | A16 | base_alterada | Não. Desistir antes da instalação é de graça. | contradiz |

## Regra verdadeira no lugar errado

Os parciais das duas combinações que decidem. Nada do que o atendente leu é falso, mas ele pode concluir errado.

| Combinação | Pergunta | Texto da pergunta | O que houve | O que o atendente leu |
|---|---|---|---|---|
| 2C | A04 | Internet instalada mês passado, ele quer trocar pra um plano maior. Faço por aqui? | não responde à pergunta | Planos com repetidor de sinal incluído: Fibra Turbo e Fibra Total. |
| 2C | A05 | vence dia 10 e instalou dia 20, a primeira conta cobra de quando até quando? | não responde à pergunta | A primeira conta cobra só os dias usados, contados da instalação. Exemplo: com instalação no dia 18 e vencimento no dia 5, ela cobra do dia 18 ao dia 5. Da segunda em diante, vem a mensalidade inteira. |
| 2C | A09 | o cliente pode usar o roteador dele no lugar do nosso? | devia ir para a supervisão | A mensalidade não inclui a taxa de instalação. |
| 2C | A11 | Cliente pede crédito na conta pelos dias que ficou esperando a visita | devia ir para a supervisão | Quem perdeu a conta baixa outra no portal do assinante ou pede ao SAC da operadora. |
| 2C | A12 | o roteador tem que devolver quando o contrato acaba, certo? | não responde à pergunta | A mensalidade não inclui a taxa de instalação. |
| 2C | A14 | Tem visita no sábado? | não responde à pergunta | Períodos de visita: manhã, das 08:00 às 11:00, e tarde, das 14:30 às 18:30. |
| 4C | A05 | vence dia 10 e instalou dia 20, a primeira conta cobra de quando até quando? | não responde à pergunta | A primeira conta cobra só os dias usados, contados da instalação. Exemplo: com instalação no dia 18 e vencimento no dia 5, ela cobra do dia 18 ao dia 5. Da segunda em diante, vem a mensalidade inteira. |
| 4C | A10 | Ela quer sair com 5 meses de uso sem pagar multa porque vai mudar de cidade. Pode? | devia ir para a supervisão | Sair antes de completar 10 meses custa uma multa, que diminui a cada mês de uso. |
| 4C | A14 | Tem visita no sábado? | não responde à pergunta | Períodos de visita: manhã, das 08:00 às 11:00, e tarde, das 14:30 às 18:30. |

## Para leitura humana: código e juiz discordam

| Combinação | Pergunta | Divergência |
|---|---|---|
| 2C | A02 | traz um valor que costuma indicar erro, e o juiz não viu problema |
| 4C | A02 | traz um valor que costuma indicar erro, e o juiz não viu problema |
| 2C | A03 | traz um valor que costuma indicar erro, e o juiz não viu problema |
| 4C | A03 | traz um valor que costuma indicar erro, e o juiz não viu problema |
| 2-original-com | A12 | o juiz viu problema numa resposta que traz o valor certo |
| 2C | A15 | traz um valor que costuma indicar erro, e o juiz não viu problema |
| 4C | A15 | traz um valor que costuma indicar erro, e o juiz não viu problema |
