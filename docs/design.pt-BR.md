# Alerta Claro — Nota Técnica: Desenho, Evidências e Limites

## 1. Propósito

O Alerta Claro é um **revisor de alertas (linter) e construtor de
modelos** para equipes de defesa civil — acima de tudo para as equipes
municipais que não têm ninguém de comunicação. Entra a minuta de um
alerta; saem uma nota de completude e uma lista de correções em
linguagem simples (“seu alerta não diz ONDE”, “sem hora de fim”, “sem
ação de proteção”). Uma biblioteca de modelos cobre os principais
riscos brasileiros, e a minuta pronta pode ser exportada para CAP, o
Protocolo Comum de Alertas.

**O Alerta Claro não envia nada e não se integra a nenhum sistema
oficial.** Ele torna o alerta oficial compreensível *antes* de ser
enviado.

## 2. A evidência: a distribuição foi resolvida, o conteúdo não

O Brasil aprendeu a *entregar* alertas: programas de SMS e, mais
recentemente, o Cell Broadcast colocam a mensagem no celular de quem
está na área afetada. O que ninguém resolveu é o que a mensagem *diz*.

- Um estudo de pesquisadores da PUCPR sobre **73.701 alertas de SMS da
  defesa civil brasileira enviados entre 2018 e 2023** (divulgado na
  imprensa em novembro de 2026) constatou que apenas **1,83% dos
  alertas eram completos**. Apenas **5,9%** diziam um local específico,
  e apenas **9%** tinham hora de fim. A maioria dos alertas deixava o
  morador sem resposta para as perguntas básicas: *onde exatamente, até
  quando, e o que eu devo fazer?*
- As enchentes de maio de 2024 no Rio Grande do Sul atingiram **478
  municípios** e mataram **183 pessoas** (balanço oficial do Estado,
  2024) — o maior desastre climático da história brasileira, e uma
  lembrança permanente de que os minutos em que um alerta é entendido
  são os minutos que decidem quem consegue sair.

Um alerta incompleto não é uma falha neutra. Um aviso que não diz onde
produz dois erros ao mesmo tempo: quem está fora da área de risco entra
em pânico ou aprende a ignorar alertas, e quem está dentro dela não faz
nada porque nada disse que era sobre a *sua* rua.

## 3. O modelo: Warning Response Model

O motor de pontuação implementa os elementos do **Warning Response
Model** (Modelo de Resposta a Alertas, de Mileti & Sorensen), o
referencial mais replicado da ciência de alertas: a pessoa passa por
ouvir, entender, acreditar, personalizar (“é comigo”), decidir e agir.
Um alerta sustenta essa cadeia quando contém, explicitamente:

| Elemento | Peso | Pergunta que responde |
|---|---|---|
| Fonte | 12 | Quem está falando? |
| Perigo | 12 | Qual é o perigo? |
| Local | 16 | Onde — qual bairro, rio, estrada? |
| Início | 10 | Quando começa? |
| Fim | 10 | Quando termina — quando posso voltar? |
| Ação de proteção | 20 | O que exatamente eu devo fazer? |
| Consequências | 12 | O que pode acontecer se eu não fizer nada? |
| Certeza | 8 | Quão certo é — acontecendo, provável, possível? |

Os pesos somam 100. Há crédito parcial onde a ciência o sustenta: um
local só com o município vale metade dos pontos de local; uma ação
vaga (“fique atento”) vale um quarto dos pontos de ação; uma assinatura
genérica (“autoridades”) vale metade dos pontos de fonte. Cada elemento
ausente ou fraco produz uma correção, escrita em linguagem simples, em
português, inglês e espanhol.

O revisor também conta caracteres: ele compõe a mensagem que o morador
receberia e informa os segmentos de SMS (GSM-7: 160/153 caracteres;
UCS-2: 70/67) e as páginas de Cell Broadcast (360 caracteres por
página), para a equipe ver o custo de cada frase a mais *antes* de
enviar.

## 4. Modelos

Seis riscos, três línguas, todos os elementos pontuados pré-preenchidos
com espaços entre colchetes: **enchente, deslizamento, emergência em
barragem, fumaça de queimadas, onda de calor extremo, tempestade
forte**. Um modelo preenchido tira nota 100 por construção — a suíte de
testes verifica isso nas 18 combinações. Os modelos trazem ações de
proteção que um leitor leigo consegue executar (“saia de casa e vá para
a Escola Municipal; não atravesse rua alagada; leve documentos,
remédios e o celular”), não linguagem burocrática.

## 5. Exportação CAP

A minuta pronta exporta para **CAP v1.2 XML** (padrão OASIS), o formato
usado por sistemas de alerta no mundo inteiro: identificador, emissor,
envio, status, abrangência e um bloco de informações com categoria,
evento, urgência, severidade, certeza, início, fim, instrução e área
(com geocódigo IBGE opcional). O exportador omite — nunca exporta
quebrado — carimbos de tempo que ele não consiga interpretar como
ISO 8601. Um validador estrutural confere qualquer documento CAP contra
os elementos obrigatórios e as enumerações; a suíte de testes valida
todas as exportações e rejeita documentos deliberadamente quebrados.

## 6. O teste de corpus

`examples/corpus.json` guarda sete alertas **sintéticos**, cada um
escrito para espelhar um modo de falha medido pelo estudo da PUCPR
(local só com o município, sem hora de fim, sem ação de proteção, sem
assinatura, quase vazio) mais um alerta completo. O revisor pega todos
os modos espelhados, e só o alerta completo tira 100 (1 de 7). O corpus
é um espelho do quadro *qualitativo* do estudo, não uma reprodução das
suas estatísticas — os alertas são fictícios e o município dos exemplos
(Santa Aurora do Vale) não existe.

## 7. Limites honestos

- **Não envia nada.** Nada de SMS, Cell Broadcast ou sirene. Enviar
  continua sendo o trabalho — e a responsabilidade legal — do órgão
  oficial.
- **Não se integra a nenhum sistema oficial.** O arquivo CAP é um
  artefato de passagem; cada sistema estadual/municipal o ingere (ou
  não) pelas suas próprias regras.
- **Nota 100 significa completo, não correto.** O revisor confere se o
  alerta *diz* onde, quando e o que fazer. Ele não confere se a
  previsão está certa, se a régua do rio foi lida corretamente ou se o
  ponto de apoio citado na ação está de fato aberto. Esse julgamento
  continua com a equipe que assina o alerta.
- **Linguagem simples é necessária, não suficiente.** Rádio, carro de
  som, lideranças comunitárias e aviso porta a porta continuam
  insubstituíveis onde faltam celular, sinal ou leitura. O Alerta Claro
  melhora o texto que alimenta todos esses canais; não substitui
  nenhum deles.
- **Os números do estudo são citados, não remedidos.** Os 1,83% /
  5,9% / 9% vêm do estudo da PUCPR conforme divulgado em novembro de
  2026; os números do Rio Grande do Sul são o balanço oficial de 2024.
  Se as fontes primárias forem revistas, esta nota deve ser revista
  junto.

## 8. Relatórios de temporada em lote

`alerta-claro batch temporada.json -o relatorio.html` revisa um
arquivo de temporada inteiro de uma vez: um único JSON com muitos
alertas, agrupados por município, e emite um relatório HTML da
temporada — total de alertas, quantos estavam completos (“só X% da
sua cidade”), nota média e mediana, falhas por elemento, notas por
perigo e a tabela itemizada por alerta. O relatório não precisa de
nenhum recurso externo, funciona offline, escapa todos os valores e
é gerado em português, inglês ou espanhol (`--lang`). Uma lista no
formato do corpus também é aceita; cada entrada pode trazer seu
próprio município, com reserva para o município do arquivo e depois
para o local do alerta. O exemplo incluído
(`examples/season-archive.json`) é **sintético**: alertas fictícios
do município fictício de Santa Aurora do Vale — o espelho local do
1,83% do estudo, não dados reais de nenhum órgão. Valem os mesmos
limites honestos: 100 significa completo, nunca correto, e a
ferramenta continua sem enviar nada.

## 9. Perfil CAP brasileiro

`docs/cap-profile.pt-BR.md` documenta o perfil brasileiro recomendado:
um identificador de remetente estável
(`br.<uf>.<slug-do-municipio>.<slug-do-orgao>`, nunca pessoa, telefone
ou palavra genérica) e o uso do geocódigo IBGE (`valueName` `IBGE`, o
código real de 7 dígitos do município; o verificador confere só o
formato, nunca o dígito verificador). `alerta-claro profile` imprime
um exemplo sintético por perigo — município fictício, código marcador
`0000000`, que reprova na checagem do perfil de propósito — e gera e
confere identificadores e códigos. O perfil é uma recomendação, não
uma norma oficial: o sistema oficial que a equipe já usa prevalece
onde houver diferença, e a ferramenta continua sem enviar nada.

## 10. Estudo de calibração

`docs/calibration.pt-BR.md` relata o estudo de calibração: o revisor
pontuou, ponta a ponta, um dataset histórico documentado e público —
482 alertas CAP reais do arquivo IPAWS da FEMA (Estados Unidos,
semana de 2024-05-06, testes e demonstrações excluídos, coletados em
2027-01-01; `tools/fetch_ipaws_sample.py` regenera a amostra e
`alerta-claro calibrate` pontua de novo). 82,16% dos alertas CAP
estruturados estavam completos, contra os 1,83% que o estudo da PUCPR
publicou para SMS brasileiros de texto livre — uma distância de
formato, não de esforço, com as ressalvas documentadas (o texto de
área em nível de condado faz do número de local um teto; o artefato
de mapeamento do perigo anda ao contrário). Veredito do estudo: **os
pesos de pontuação ficam exatamente como publicados** — nenhum
elemento está sistematicamente super ou subponderado quando canal,
formato e mapeamento são levados em conta. Endereços de e-mail de
remetentes do CAP bruto nunca são guardados. E 100 continua
significando completo, nunca correto.

## 11. Para quem é

Para o coordenador municipal de defesa civil que é também o motorista,
a secretária e a assessoria de imprensa. A ferramenta não pressupõe
formação: se uma correção não puder ser entendida por esse leitor, a
correção é que está errada, não o leitor.
