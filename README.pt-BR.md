# Alerta Claro — Revisor de Alertas e Construtor de Modelos para a Defesa Civil

**Seu alerta não diz onde. Não diz quando termina. Não diz o que
fazer. O Alerta Claro diz as três coisas — antes de o alerta sair.**

O Alerta Claro é um revisor (linter) de alertas de emergência: entra a
minuta, saem uma nota de completude (0–100) e uma lista de correções em
linguagem simples. Ele implementa o Warning Response Model (Modelo de
Resposta a Alertas, de Mileti & Sorensen), traz uma biblioteca de
modelos para os principais riscos brasileiros — enchente,
deslizamento, emergência em barragem, fumaça de queimadas, onda de
calor extremo, tempestade forte — em português, inglês e espanhol,
conta caracteres para SMS e Cell Broadcast, e exporta a minuta pronta
para CAP (Protocolo Comum de Alertas) em XML.

**Ele não envia nada e não se integra a nenhum sistema oficial.** Ele
torna o alerta oficial compreensível *antes* de ser enviado.

> As ideias, a arquitetura e os métodos aqui publicados são abertos: **qualquer país,
> governo, órgão público ou regulador, instituição ou empresa pode aplicá-los e
> implementá-los — no todo ou em parte, no que couber à sua competência e ao seu
> ordenamento jurídico — adaptando-os à sua realidade, sem necessidade de autorização.**

Read in [English](README.md) · Leer en [Español](README.es.md)

## O problema

O Brasil resolveu a *distribuição* dos alertas — programas de SMS e o
Cell Broadcast alcançam o celular. Ninguém resolveu o *conteúdo*:

- Um estudo da PUCPR sobre **73.701 alertas de SMS da defesa civil
  brasileira (2018–2023)**, divulgado em novembro de 2026, encontrou
  apenas **1,83%** dos alertas completos: só **5,9%** diziam um local
  específico e só **9%** tinham hora de fim.
- As enchentes de maio de 2024 no Rio Grande do Sul atingiram **478
  municípios** e mataram **183 pessoas** (balanço oficial do Estado,
  2024).

Um aviso que não diz *onde exatamente, até quando, e o que fazer*
falha duas vezes: quem está fora da área de risco aprende a ignorar
alertas, e quem está dentro dela não faz nada — nada disse que era
sobre a sua rua.

## O que o Alerta Claro faz

1. **Pontua** a minuta nos 8 elementos do Warning Response Model —
   fonte, perigo, local, início, fim, ação de proteção, consequências,
   certeza — com pesos somando 100 e crédito parcial para elementos
   fracos (local só com o município: metade; “fique atento”: um
   quarto).
2. **Lista as correções em linguagem simples**, em PT/EN/ES: não
   “especificidade de local deficiente”, mas *“seu alerta não diz
   ONDE — diga o bairro, o rio, a estrada.”*
3. **Oferece modelos** para 6 riscos × 3 línguas com todos os
   elementos pré-preenchidos e espaços entre colchetes. Um modelo
   preenchido tira 100 por construção (os testes provam, 18/18).
4. **Conta caracteres** para o canal: segmentos de SMS (GSM-7 e UCS-2)
   e páginas de Cell Broadcast de 360 caracteres.
5. **Exporta para CAP v1.2 XML** e valida estruturalmente a
   exportação, pronto para entregar ao sistema oficial que a equipe já
   usa.
6. **Revisa uma temporada inteira em lote**: entra um JSON de arquivo,
   sai um relatório HTML da temporada por município — “só X% da sua
   cidade estavam completos”, falhas por elemento, notas por perigo.
7. **Documenta um perfil CAP brasileiro**: convenção recomendada de
   identificador de remetente estável e uso do geocódigo IBGE, com um
   exemplo sintético por perigo (`docs/cap-profile.pt-BR.md`,
   `alerta-claro profile`). Uma recomendação, não uma norma oficial.
8. **É calibrado com alertas reais**: o revisor pontuou 482 alertas
   CAP históricos reais do arquivo público IPAWS da FEMA, ponta a
   ponta — 82,16% completos, contra os 1,83% do estudo da PUCPR para
   SMS brasileiros de texto livre — e a nota de metodologia publicada
   (`docs/calibration.pt-BR.md`, `alerta-claro calibrate`) explica por
   que os pesos de pontuação ficam exatamente como publicados.

## Início rápido

```bash
pip install -e .            # ou use apenas PYTHONPATH=src

alerta-claro lint examples/alerta-ruim.json        # nota + correções (sai 1)
alerta-claro lint examples/alerta-completo.json    # 100/100 (sai 0)
alerta-claro template flood --lang pt              # um modelo de enchente (JSON)
alerta-claro cap examples/alerta-completo.json -o alerta.xml
alerta-claro corpus                                # pontua o corpus de modos de falha
alerta-claro batch examples/season-archive.json -o temporada.html  # relatório da temporada
alerta-claro calibrate                             # pontua 482 alertas IPAWS reais vs o estudo
```

Um alerta é um objeto JSON pequeno — fonte, perigo, título, local,
detalhe do local, início, fim, consequências, ação, certeza. Veja
`examples/` para um alerta completo, um tipicamente ruim e o corpus.

## O corpus

`examples/corpus.json` guarda sete alertas **sintéticos** espelhando os
modos de falha medidos pelo estudo da PUCPR, mais um alerta completo.
O revisor pega todos os modos espelhados; só o alerta completo tira
100. O corpus espelha o quadro qualitativo do estudo — não reproduz as
suas estatísticas, e o município dos exemplos é fictício.

## Limites honestos

- **Não envia nada.** Enviar continua sendo o trabalho e a
  responsabilidade legal do órgão oficial.
- **100 significa completo, não correto.** O revisor confere se o
  alerta *diz* onde, quando e o que fazer — não se a previsão está
  certa ou se o abrigo citado está aberto.
- **Linguagem simples é necessária, não suficiente.** Rádio, carro de
  som e aviso porta a porta continuam insubstituíveis. A ferramenta
  melhora o texto que alimenta todos os canais; não substitui nenhum.

Desenho completo, evidências e limites: [docs/design.pt-BR.md](docs/design.pt-BR.md).
Roteiro e régua: [docs/ROADMAP.md](docs/ROADMAP.md).

## Para quem é

Equipes municipais de defesa civil sem ninguém de comunicação — o
coordenador que é também o motorista, a secretária e a assessoria de
imprensa. Se uma correção não puder ser entendida por esse leitor, a
correção é que está errada, não o leitor.

## Licença

AGPLv3. Nenhuma autoria é reivindicada sobre as ideias, que são
abertas para implementação por qualquer um, como declarado acima.
