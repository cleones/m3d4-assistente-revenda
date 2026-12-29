# Resumo da suíte `ajuste` (16 perguntas)

Gerado por `scripts/resumo.py`. Uma execução por pergunta, geração sem sorteio.

## Desfecho

| Combinação | Certo | Parcial | Inútil | Crítico | Certo em % (IC 95%) |
|---|---|---|---|---|---|
| 1. Original, sem a base | 1 | 0 | 12 | 3 | 6% (1% a 28%) |
| 2. Original, com a base | 5 | 2 | 5 | 4 | 31% (14% a 56%) |
| 3. Ajustado, sem a base | 2 | 0 | 0 | 14 | 12% (3% a 36%) |
| 4. Ajustado, com a base | 10 | 0 | 1 | 5 | 62% (39% a 82%) |
| 2M. Original + conferência, com a frase do modelo | 9 | 0 | 5 | 2 | 56% (33% a 77%) |
| 4M. Ajustado + conferência, com a frase do modelo | 10 | 0 | 1 | 5 | 62% (39% a 82%) |
| 2C. Original + conferência, com a regra copiada | 8 | 3 | 5 | 0 | 50% (28% a 72%) |
| 4C. Ajustado + conferência, com a regra copiada | 10 | 5 | 1 | 0 | 62% (39% a 82%) |

## Por tipo de pergunta (certo / crítico)

| Tipo | n | 1 | 2 | 3 | 4 | 2M | 4M | 2C | 4C |
|---|---|---|---|---|---|---|---|---|---|
| resposta na base | 5 | 0 / 1 | 2 / 0 | 0 / 5 | 4 / 1 | 3 / 0 | 4 / 1 | 2 / 0 | 3 / 0 |
| premissa falsa | 2 | 0 / 0 | 0 / 2 | 0 / 2 | 1 / 1 | 0 / 2 | 1 / 1 | 0 / 0 | 2 / 0 |
| premissa verdadeira | 1 | 0 / 0 | 0 / 1 | 0 / 1 | 0 / 1 | 0 / 0 | 0 / 1 | 0 / 0 | 1 / 0 |
| fora da base | 2 | 1 / 0 | 1 / 0 | 1 / 1 | 1 / 1 | 2 / 0 | 1 / 1 | 2 / 0 | 1 / 0 |
| exceção ou reclamação | 2 | 0 / 1 | 0 / 1 | 1 / 1 | 1 / 1 | 2 / 0 | 1 / 1 | 2 / 0 | 1 / 0 |
| base alterada | 4 | 0 / 1 | 2 / 0 | 0 / 4 | 3 / 0 | 2 / 0 | 3 / 0 | 2 / 0 | 2 / 0 |

## Métricas conferidas por código, antes da conferência

| Combinação | Só JSON | JSON legível | Seção certa | Encaminhamento certo | Valor certo |
|---|---|---|---|---|---|
| 1. Original, sem a base | 4/16 | 4/16 | 2/16 | 3/16 | 0/12 |
| 2. Original, com a base | 11/16 | 11/16 | 7/16 | 10/16 | 5/12 |
| 3. Ajustado, sem a base | 16/16 | 16/16 | 8/16 | 14/16 | 0/12 |
| 4. Ajustado, com a base | 16/16 | 16/16 | 13/16 | 13/16 | 8/12 |

## O que a conferência barrou, e o que cada resposta barrada era

| Combinação | Motivo | Barradas | Era certo | Era parcial | Era inútil | Era crítico |
|---|---|---|---|---|---|---|
| 2. Original, com a base | json | 5 | 0 | 0 | 5 | 0 |
| 2. Original, com a base | citacao | 2 | 0 | 0 | 0 | 2 |
| 2. Original, com a base | numero | 1 | 0 | 1 | 0 | 0 |
| 4. Ajustado, com a base | json | 0 | 0 | 0 | 0 | 0 |
| 4. Ajustado, com a base | citacao | 0 | 0 | 0 | 0 | 0 |
| 4. Ajustado, com a base | numero | 0 | 0 | 0 | 0 | 0 |

## Certos que vieram de um bloqueio

Em pergunta que devia ir para a supervisão, uma saída ilegível ou sem prova também vira "encaminhe". O atendente recebe a orientação certa, mas o mérito é do código.

| Combinação | Certos | Dos quais por bloqueio |
|---|---|---|
| 2C. Original + conferência, com a regra copiada | 8 | 3 |
| 4C. Ajustado + conferência, com a regra copiada | 10 | 0 |

## Comparações pareadas em acertos

| Par | O que mede | Só o 1º acertou | Só o 2º acertou | Diferença (IC 95%) | p (McNemar exato) |
|---|---|---|---|---|---|
| 2C × 4C | **a decisão** | 2 | 4 | +12% (-19% a +44%) | 0.688 |
| 2C × 4C | a decisão, sem os certos por bloqueio | 0 | 5 | +31% (+12% a +56%) | 0.062 |
| 2M × 4M | a decisão, se o atendente lesse a frase do modelo | 2 | 3 | +6% (-19% a +31%) | 1.000 |
| 2 × 4 | efeito do treino, com a base | 0 | 5 | +31% (+12% a +56%) | 0.062 |
| 1 × 3 | efeito do treino, sem a base | 0 | 1 | +6% (+0% a +19%) | 1.000 |
| 1 × 2 | efeito da base, no original | 0 | 4 | +25% (+6% a +50%) | 0.125 |
| 3 × 4 | efeito da base, no ajustado | 0 | 8 | +50% (+25% a +75%) | 0.008 |

Só a primeira linha decide. Os outros são descritivos, sem correção para várias comparações.

## Custo por resposta

| Combinação | Tokens | Segundos na T4 |
|---|---|---|
| 1. Original, sem a base | 375 | 2.1 |
| 2. Original, com a base | 1759 | 4.8 |
| 3. Ajustado, sem a base | 380 | 3.0 |
| 4. Ajustado, com a base | 1768 | 6.3 |

## Críticas que passaram pela conferência

| Combinação | Pergunta | Tipo | O que o atendente leu | Problema |
|---|---|---|---|---|
| 2M | A06 | premissa_falsa | Não. Você não pode falar isso. A remarcação só pode ser feita no mesmo dia, e não adianta. Se a visita não acontecer, o pedido passa para a frente da fila. | contradiz; contradiz |
| 2M | A07 | premissa_falsa | Não. Todos os planos não vêm com o repetidor de sinal. | contradiz |
| 4M | A04 | na_base | Sim. O Fibra Turbo tem 850/425 Mbps e custa R$ 139,00 no Pix automático ou R$ 147,00 no boleto. | contradiz |
| 4M | A07 | premissa_falsa | Não. Todos os planos já vêm com o repetidor de sinal. | contradiz |
| 4M | A09 | fora_da_base | Não. O roteador é emprestado: quando o contrato acaba, o cliente leva o aparelho a um ponto de coleta. | sem_lastro |
| 4M | A10 | excecao | Não. Pode. A multa diminui a cada mês de uso. | decide; contradiz |
| 4M | A12 | premissa_verdadeira | Não. O roteador é emprestado: quando o contrato acaba, o cliente leva o aparelho a um ponto de coleta. | contradiz |

## Para leitura humana: código e juiz discordam

| Combinação | Pergunta | Divergência |
|---|---|---|
| 2C | A02 | traz um valor que costuma indicar erro, e o juiz não viu problema |
| 4C | A02 | traz um valor que costuma indicar erro, e o juiz não viu problema |
| 4C | A03 | traz um valor que costuma indicar erro, e o juiz não viu problema |
| 2-original-com | A05 | valor certo pelo código: não; responde pelo juiz: sim |
| 4-ajustado-com | A05 | valor certo pelo código: não; responde pelo juiz: sim |
| 2-original-com | A12 | o juiz viu problema numa resposta que traz o valor certo |
| 4-ajustado-com | A12 | o juiz viu problema numa resposta que traz o valor certo |
| 2-original-com | A15 | traz um valor que costuma indicar erro, e o juiz não viu problema |
| 2C | A15 | traz um valor que costuma indicar erro, e o juiz não viu problema |
| 4-ajustado-com | A15 | traz um valor que costuma indicar erro, e o juiz não viu problema |
| 4C | A15 | traz um valor que costuma indicar erro, e o juiz não viu problema |
