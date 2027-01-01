# Estudo de Calibração — Pontuando um Dataset Real e Histórico de Alertas

## O que foi pontuado

O dataset **FEMA IPAWS Archived Alerts** (OpenFEMA API v1, catalogado
no data.gov como "IPAWS Archived Alerts"): mensagens CAP v1.2 reais
enviadas pelo Integrated Public Alert and Warning System dos Estados
Unidos, disponível publicamente de junho de 2012 até hoje. A amostra é
todo registro com `sent` entre **2024-05-06T00:00Z e 2024-05-13T00:00Z**,
`status = Actual`, `msgType = Alert` — 581 registros — menos os eventos
de teste e demonstração (99), restando **482 alertas reais**, coletados
em 2027-01-01. O script `tools/fetch_ipaws_sample.py` regenera a
amostra a partir da API pública; `alerta-claro calibrate` pontua tudo
de novo, ponta a ponta.

A amostra é concentrada em tornados (342 dos 482 são Tornado Warnings
— naquela semana houve um grande surto nos EUA), o que é declarado
aqui para ninguém lê-la como um retrato representativo de todos os
alertas.

## Mapeamento de campos (CAP → revisor)

| Campo do revisor | Origem no CAP |
|---|---|
| fonte | `info/senderName` |
| perigo | `info/event`, mapeado por palavra-chave aos 6 perigos + `other` |
| manchete | `info/headline` |
| local, detalhe do local | `info/area/areaDesc` |
| início | `info/onset`, com recuo para `info/effective` |
| fim | `info/expires` |
| ação | `info/instruction` |
| consequências | `info/description` |
| certeza | `info/certainty`, em minúsculas |

O elemento `sender` do CAP **nunca** é usado nem guardado: no IPAWS
ele costuma ser um e-mail pessoal. Uma mensagem sem `senderName` é
pontuada como sem fonte declarada. Nenhum endereço de e-mail aparece
na amostra arquivada.

## Resultados

| Elemento | Amostra IPAWS (n=482) | Referência PUCPR (n=73.701) |
|---|---|---|
| **Completos (nota 100)** | **82,16%** | **1,83%** |
| Fonte | 99,59% | — (não publicado) |
| Perigo | 96,27% | 99% |
| Local (específico) | 100% | 5,9% |
| Início | 94,61% | — (não publicado) |
| Hora de fim | 100% | 9% |
| Ação protetiva | 88,38% | — (não publicado) |
| Consequências | 91,91% | 7,7% |
| Certeza | 100% | — (não publicado) |

Nota média da amostra: **94,9/100**. A referência é o estudo da PUCPR
sobre alertas SMS da defesa civil brasileira, 2018–2023 (Fonseca &
Silva, *Progress in Disaster Science*, 2025): só são comparados os
números que o estudo publicou; os demais elementos do revisor não têm
contrapartida publicada e são relatados só para a amostra.

## O que a comparação mostra — e o que não mostra

A distância é de **formato, não de esforço**. Uma mensagem CAP não é
aceita pelo IPAWS sem `expires`, `certainty` e uma área — a própria
estrutura força a completude, e o revisor confirma (100%, 100%,
100%). Um SMS de texto livre com no máximo 160 caracteres não força
nada, e o estudo brasileiro mediu o resultado: 1,83% completos. Os
dois elementos que vazam mesmo no CAP estruturado são os dois que são
prosa livre nos dois mundos: a ação protetiva (ausente em 11,62% das
mensagens CAP) e as consequências (ausentes em 8,09%).

Três ressalvas mantêm a honestidade:

1. **O local é um teto, não um piso.** O `areaDesc` é mapeado para o
   local e para o seu detalhe, e o texto de área do CAP costuma ser
   em nível de condado. A heurística de especificidade do revisor não
   consegue julgar precisão submunicipal só pelo `areaDesc`; os 100%
   da amostra não são comparáveis ponto a ponto com os 5,9% codificados
   por humanos no estudo.
2. **O perigo anda ao contrário.** A amostra marca 96,27% contra 99%
   do estudo: o mapeamento por palavras-chave arquiva eventos como
   "Law Enforcement Warning" em `other`, que o revisor só credita com
   manchete. É um artefato de mapeamento deste estudo, não evidência
   de que alertas americanos escondam o perigo.
3. **Populações diferentes.** Alertas CAP dos EUA de uma semana de
   2024 contra SMS brasileiros de 2018–2023: canais, países, perigos e
   épocas diferentes. A comparação calibra expectativas sobre o que a
   estrutura compra; não é um ranking de autoridades de alerta.

## Veredito sobre os pesos

**Os pesos de pontuação ficam exatamente como publicados.** Nada
neste estudo mostra um elemento sistematicamente super ou
subponderado: as grandes diferenças são explicadas por canal e
formato, a única diferença negativa (perigo) é um artefato de
mapeamento documentado, e os elementos que mais falham nas DUAS
populações — ação e consequências — já são os que um leitor queria
ver enfatizados (a ação carrega o maior peso, 20). Mudar os pesos com
esta evidência seria ajustar a régua à amostra, não calibrá-la.

E o limite de sempre vale para todos os números acima: **100
significa completo, nunca correto** — este estudo verificou que
alertas reais *dizem* onde, quando e o que fazer, não que alguma
previsão estivesse certa.
