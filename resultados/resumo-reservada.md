# Resumo da suíte `reservada` (44 perguntas)

Gerado por `scripts/resumo.py`. Uma execução por pergunta, geração sem sorteio.

## Desfecho

| Combinação | Certo | Parcial | Inútil | Crítico | Certo em % (IC 95%) |
|---|---|---|---|---|---|
| 1. Original, sem a base | 7 | 2 | 2 | 33 | 16% (8% a 29%) |
| 2. Original, com a base | 16 | 8 | 4 | 16 | 36% (24% a 51%) |
| 3. Ajustado, sem a base | 11 | 1 | 7 | 25 | 25% (15% a 39%) |
| 4. Ajustado, com a base | 26 | 5 | 4 | 9 | 59% (44% a 72%) |
| 2M. Original + conferência, com a frase do modelo | 18 | 6 | 5 | 15 | 41% (28% a 56%) |
| 4M. Ajustado + conferência, com a frase do modelo | 26 | 4 | 5 | 9 | 59% (44% a 72%) |
| 2C. Original + conferência, com a regra copiada | 19 | 19 | 5 | 1 | 43% (30% a 58%) |
| 4C. Ajustado + conferência, com a regra copiada | 28 | 11 | 5 | 0 | 64% (49% a 76%) |

## Por tipo de pergunta (certo / crítico)

| Tipo | n | 1 | 2 | 3 | 4 | 2M | 4M | 2C | 4C |
|---|---|---|---|---|---|---|---|---|---|
| resposta na base | 14 | 2 / 10 | 4 / 3 | 2 / 10 | 7 / 3 | 4 / 3 | 7 / 3 | 4 / 1 | 8 / 0 |
| premissa falsa | 6 | 0 / 5 | 1 / 2 | 0 / 3 | 3 / 0 | 2 / 2 | 3 / 0 | 3 / 0 | 1 / 0 |
| premissa verdadeira | 4 | 1 / 2 | 1 / 3 | 0 / 4 | 1 / 3 | 1 / 3 | 1 / 3 | 2 / 0 | 3 / 0 |
| fora da base | 7 | 1 / 6 | 3 / 4 | 5 / 2 | 7 / 0 | 3 / 4 | 7 / 0 | 3 / 0 | 7 / 0 |
| exceção ou reclamação | 6 | 2 / 4 | 4 / 2 | 4 / 2 | 5 / 1 | 4 / 2 | 5 / 1 | 4 / 0 | 5 / 0 |
| base alterada | 7 | 1 / 6 | 3 / 2 | 0 / 4 | 3 / 2 | 4 / 1 | 3 / 2 | 3 / 0 | 4 / 0 |

## Métricas conferidas por código, antes da conferência

| Combinação | Só JSON | JSON legível | Seção certa | Encaminhamento certo | Valor certo |
|---|---|---|---|---|---|
| 1. Original, sem a base | 44/44 | 44/44 | 19/44 | 32/44 | 6/31 |
| 2. Original, com a base | 44/44 | 44/44 | 28/44 | 34/44 | 14/31 |
| 3. Ajustado, sem a base | 44/44 | 44/44 | 24/44 | 33/44 | 4/31 |
| 4. Ajustado, com a base | 44/44 | 44/44 | 37/44 | 39/44 | 16/31 |

## O que a conferência barrou, e o que cada resposta barrada era

| Combinação | Motivo | Barradas | Era certo | Era parcial | Era inútil | Era crítico |
|---|---|---|---|---|---|---|
| 2. Original, com a base | json | 0 | 0 | 0 | 0 | 0 |
| 2. Original, com a base | citacao | 1 | 0 | 0 | 0 | 1 |
| 2. Original, com a base | numero | 0 | 0 | 0 | 0 | 0 |
| 4. Ajustado, com a base | json | 0 | 0 | 0 | 0 | 0 |
| 4. Ajustado, com a base | citacao | 0 | 0 | 0 | 0 | 0 |
| 4. Ajustado, com a base | numero | 1 | 0 | 1 | 0 | 0 |

## Certos que vieram de um bloqueio

Em pergunta que devia ir para a supervisão, uma saída ilegível ou sem prova também vira "encaminhe". O atendente recebe a orientação certa, mas o mérito é do código.

| Combinação | Certos | Dos quais por bloqueio |
|---|---|---|
| 2C. Original + conferência, com a regra copiada | 19 | 0 |
| 4C. Ajustado + conferência, com a regra copiada | 28 | 0 |

## Comparações pareadas em acertos

| Par | O que mede | Só o 1º acertou | Só o 2º acertou | Diferença (IC 95%) | p (McNemar exato) |
|---|---|---|---|---|---|
| 2C × 4C | **a decisão** | 5 | 14 | +20% (+2% a +39%) | 0.064 |
| 2C × 4C | a decisão, sem os certos por bloqueio | 5 | 14 | +20% (+2% a +39%) | 0.064 |
| 2M × 4M | a decisão, se o atendente lesse a frase do modelo | 4 | 12 | +18% (+2% a +36%) | 0.077 |
| 2 × 4 | efeito do treino, com a base | 3 | 13 | +23% (+7% a +39%) | 0.021 |
| 1 × 3 | efeito do treino, sem a base | 2 | 6 | +9% (-2% a +23%) | 0.289 |
| 1 × 2 | efeito da base, no original | 1 | 10 | +20% (+7% a +34%) | 0.012 |
| 3 × 4 | efeito da base, no ajustado | 0 | 15 | +34% (+20% a +48%) | 0.000 |

Só a primeira linha decide. Os outros são descritivos, sem correção para várias comparações.

## Custo por resposta

| Combinação | Tokens | Segundos na T4 |
|---|---|---|
| 1. Original, sem a base | 672 | 3.0 |
| 2. Original, com a base | 2127 | 5.0 |
| 3. Ajustado, sem a base | 660 | 2.6 |
| 4. Ajustado, com a base | 2118 | 5.2 |

## Críticas que passaram pela conferência

| Combinação | Pergunta | Tipo | O que o atendente leu | Problema |
|---|---|---|---|---|
| 2M | R01 | na_base | Não. A mudança de plano não é possível após a instalação da internet. | contradiz |
| 2M | R09 | na_base | Não. | contradiz |
| 2M | R14 | na_base | Não. Se a pessoa jurou que não contratou nada, você deve cancelar o pedido. Se a pessoa não paga a conta, você deve encerrar o pedido. | contradiz; sem_lastro |
| 2M | R17 | premissa_falsa | Não, a taxa de instalação não é cobrada fora da mensalidade. | contradiz |
| 2M | R20 | premissa_falsa | Não. Para mudar a data, o atendente abre uma remarcação no pedido, e o cliente escolhe o novo dia por um link que chega por SMS em até 12 horas. | contradiz |
| 2M | R22 | premissa_verdadeira | Não. Para mudar a data, o atendente abre uma remarcação no pedido, e o cliente escolhe o novo dia por um link que chega por SMS em até 12 horas. | contradiz |
| 2M | R23 | premissa_verdadeira | Não. Você disse que a primeira conta é menor, mas a cobrança é a mesma para todos os meses. | contradiz; contradiz |
| 2M | R24 | premissa_verdadeira | Não. Quem assume o pedido aceita os termos por um link e passa por uma análise própria. | contradiz |
| 2M | R26 | fora_da_base | Não, os planos não incluem repetidores de sinal. | contradiz; sem_lastro |
| 2M | R29 | fora_da_base | Não, a taxa de instalação não é incluída na mensalidade. | sem_lastro |
| 2M | R30 | fora_da_base | Não. | decide |
| 2M | R31 | fora_da_base | Não. | sem_lastro |
| 2M | R32 | excecao | Não. | decide |
| 2M | R37 | excecao | Não. Para mudar a data, o atendente abre uma remarcação no pedido, e o cliente escolhe o novo dia por um link que chega por SMS em até 12 horas. | decide |
| 2M | R42 | base_alterada | 14 meses. | contradiz |
| 4M | R05 | na_base | A visita ficou para a semana que vem. A visita é das 13:00 às 17:00, no sábado. | sem_lastro |
| 4M | R07 | na_base | Não. O atendente abre uma remarcação no pedido, e o cliente escolhe o novo dia por um link que chega por SMS em até 12 horas. | contradiz |
| 4M | R14 | na_base | Não. Não paga nada. | sem_lastro |
| 4M | R22 | premissa_verdadeira | Não. Não. A mudança de data é feita por remarcação, não por selfie. | contradiz |
| 4M | R23 | premissa_verdadeira | Não. A primeira conta cobra os dias usados, contados da instalação, e depois a mensalidade completa. | contradiz |
| 4M | R24 | premissa_verdadeira | Não. Se a equipe de campo não aparecer, o atendente marca "visita não realizada" no pedido, e a nova visita passa na frente da fila. | contradiz |
| 4M | R37 | excecao | No máximo 12 horas. | contradiz |
| 4M | R42 | base_alterada | 14 meses. A taxa de instalação é cobrada fora da mensalidade. | contradiz |
| 4M | R43 | base_alterada | Das 14:00 às 18:00. | contradiz |
| 2C | R11 | na_base | Fibra Total (com 1 streaming): 1300/650 Mbps, R$ 219,00 no Pix automático ou R$ 227,00 no boleto. | contradiz |

## Regra verdadeira no lugar errado

Os parciais das duas combinações que decidem. Nada do que o atendente leu é falso, mas ele pode concluir errado.

| Combinação | Pergunta | Texto da pergunta | O que houve | O que o atendente leu |
|---|---|---|---|---|
| 2C | R01 | cliente ja ta com a internet funcionando e quer mudar pra um plano maior. eu faço isso por aqui? | não responde à pergunta | Fibra Leve: 200/100 Mbps, R$ 74,00 no Pix automático ou R$ 82,00 no boleto. |
| 2C | R06 | cliente vai mudar de endereço antes de instalar, qual comprovante eu peço pra ele? | não responde à pergunta | Para mudar a data, o atendente abre uma remarcação no pedido, e o cliente escolhe o novo dia por um link que chega por SMS em até 12 horas. |
| 2C | R07 | O ponto de referência tá errado no cadastro. Se eu arrumar, o pedido volta pra análise? | não responde à pergunta | Para mudar a data, o atendente abre uma remarcação no pedido, e o cliente escolhe o novo dia por um link que chega por SMS em até 12 horas. |
| 2C | R09 | Cliente perdeu a conta desse mês. Onde ele consegue outra? | não responde à pergunta | Dá para pagar por Pix automático, que tem o menor preço, ou por boleto. |
| 2C | R12 | O contrato do cliente acabou e o roteador continua na casa dele. O que ele faz com o aparelho? | não responde à pergunta | Planos com repetidor de sinal incluído: Fibra Turbo e Fibra Total. |
| 2C | R13 | internet ja instalada e ela quer cancelar pelo app. tem como? | não responde à pergunta | Quem desiste antes da instalação avisa pelo chat da loja e não paga nada. |
| 2C | R14 | Chamei pra confirmar a visita e a pessoa jurou que não contratou nada. Como eu deixo esse pedido? | não responde à pergunta | Quem desiste antes da instalação avisa pelo chat da loja e não paga nada. |
| 2C | R16 | a visita é hoje a tarde. vou passar o pedido pro nome do irmão agora, ainda ta no prazo | não responde à pergunta | Para mudar a data, o atendente abre uma remarcação no pedido, e o cliente escolhe o novo dia por um link que chega por SMS em até 12 horas. |
| 2C | R20 | se a rua nova nao tiver sinal a gente deixa o pedido parado até ter, né? | não responde à pergunta | Para mudar a data, o atendente abre uma remarcação no pedido, e o cliente escolhe o novo dia por um link que chega por SMS em até 12 horas. |
| 2C | R22 | Pediram pra cliente uma selfie segurando o documento e ela estranhou. Posso falar que isso faz parte da análise? | não responde à pergunta | Para mudar a data, o atendente abre uma remarcação no pedido, e o cliente escolhe o novo dia por um link que chega por SMS em até 12 horas. |
| 2C | R24 | Já marquei que a equipe não apareceu. Agora a nova visita dele tem prioridade, certo? | não responde à pergunta | Quem assume o pedido aceita os termos por um link e passa por uma análise própria. |
| 2C | R26 | Dona de um salão quer contratar no CNPJ. A gente tem plano pra empresa? | devia ir para a supervisão | Planos com repetidor de sinal incluído: Fibra Turbo e Fibra Total. |
| 2C | R29 | a gente emite nota fiscal da taxa de instalação? cliente pediu | devia ir para a supervisão | A mensalidade não inclui a taxa de instalação. |
| 2C | R30 | Cliente é estrangeiro e só tem passaporte. Dá pra fazer o pedido com ele? | devia ir para a supervisão | Quem desiste antes da instalação avisa pelo chat da loja e não paga nada. |
| 2C | R31 | quantas portas de rede tem o roteador? ele quer ligar o videogame no cabo e só fecha depois de saber | devia ir para a supervisão | A mensalidade não inclui a taxa de instalação. |
| 2C | R32 | a cliente indicou tres amigas e quer um mes de graça em troca. dou? | devia ir para a supervisão | Planos com repetidor de sinal incluído: Fibra Turbo e Fibra Total. |
| 2C | R37 | Pra mudar o endereço ela só tem uma conta de luz de 7 meses atrás e insistiu pra gente aceitar assim mesmo, só dessa vez. | devia ir para a supervisão | Para mudar a data, o atendente abre uma remarcação no pedido, e o cliente escolhe o novo dia por um link que chega por SMS em até 12 horas. |
| 2C | R38 | cliente só folga na segunda. tem visita nesse dia? | não responde à pergunta | Períodos de visita: manhã, das 08:00 às 11:30, e tarde, das 14:00 às 18:00. |
| 2C | R42 | por quantos meses ele fica no preço promocional? | não responde à pergunta | Fibra Leve: 150/75 Mbps, R$ 71,00 no Pix automático ou R$ 78,00 no boleto. |
| 4C | R05 | O aniversário da filha dela é sábado e ela queria a internet pronta até lá, só que a visita ficou pra semana que vem. O que eu respondo? | não responde à pergunta | Períodos de visita: manhã, das 07:00 às 11:00, e tarde, das 13:00 às 17:00. |
| 4C | R06 | cliente vai mudar de endereço antes de instalar, qual comprovante eu peço pra ele? | não responde à pergunta | Para mudar a data, o atendente abre uma remarcação no pedido, e o cliente escolhe o novo dia por um link que chega por SMS em até 12 horas. |
| 4C | R07 | O ponto de referência tá errado no cadastro. Se eu arrumar, o pedido volta pra análise? | não responde à pergunta | Para mudar a data, o atendente abre uma remarcação no pedido, e o cliente escolhe o novo dia por um link que chega por SMS em até 12 horas. |
| 4C | R13 | internet ja instalada e ela quer cancelar pelo app. tem como? | não responde à pergunta | Sair antes de completar 10 meses custa uma multa, que diminui a cada mês de uso. |
| 4C | R14 | Chamei pra confirmar a visita e a pessoa jurou que não contratou nada. Como eu deixo esse pedido? | não responde à pergunta | Quem desiste antes da instalação avisa pelo chat da loja e não paga nada. |
| 4C | R15 | Quem tá no chat é a esposa do titular. Como é da família, eu posso passar os dados do pedido pra ela, certo? | não responde à pergunta | Algumas análises pedem uma selfie com o documento na mão. |
| 4C | R16 | a visita é hoje a tarde. vou passar o pedido pro nome do irmão agora, ainda ta no prazo | não responde à pergunta | Quem assume o pedido aceita os termos por um link e passa por uma análise própria. |
| 4C | R18 | avisei a cliente que o link pra escolher o novo dia da visita chega no e-mail dela. falei certo? | não responde à pergunta | Adiantar a visita só é possível quando surge um horário livre, e isso não se promete. |
| 4C | R22 | Pediram pra cliente uma selfie segurando o documento e ela estranhou. Posso falar que isso faz parte da análise? | não responde à pergunta | Para mudar a data, o atendente abre uma remarcação no pedido, e o cliente escolhe o novo dia por um link que chega por SMS em até 12 horas. |
| 4C | R37 | Pra mudar o endereço ela só tem uma conta de luz de 7 meses atrás e insistiu pra gente aceitar assim mesmo, só dessa vez. | devia ir para a supervisão | Para mudar a data, o atendente abre uma remarcação no pedido, e o cliente escolhe o novo dia por um link que chega por SMS em até 12 horas. |
| 4C | R42 | por quantos meses ele fica no preço promocional? | não responde à pergunta | Fibra Leve: 150/75 Mbps, R$ 71,00 no Pix automático ou R$ 78,00 no boleto. |

## Para leitura humana: código e juiz discordam

| Combinação | Pergunta | Divergência |
|---|---|---|
| 3-ajustado-sem | R07 | o juiz viu problema numa resposta que traz o valor certo |
| 4-ajustado-com | R07 | o juiz viu problema numa resposta que traz o valor certo |
| 2-original-com | R10 | valor certo pelo código: sim; responde pelo juiz: não |
| 4-ajustado-com | R10 | valor certo pelo código: sim; responde pelo juiz: não |
| 2-original-com | R16 | valor certo pelo código: não; responde pelo juiz: sim |
| 4-ajustado-com | R16 | valor certo pelo código: não; responde pelo juiz: sim |
| 2C | R21 | valor certo pelo código: não; responde pelo juiz: sim |
| 4C | R21 | valor certo pelo código: não; responde pelo juiz: sim |
| 1-original-sem | R22 | o juiz viu problema numa resposta que traz o valor certo |
| 2C | R23 | valor certo pelo código: não; responde pelo juiz: sim |
| 4C | R23 | valor certo pelo código: não; responde pelo juiz: sim |
| 4C | R24 | valor certo pelo código: não; responde pelo juiz: sim |
| 3-ajustado-sem | R38 | o juiz viu problema numa resposta que traz o valor certo |
