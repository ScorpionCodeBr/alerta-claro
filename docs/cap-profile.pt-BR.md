# Perfil CAP brasileiro — remetente e geocódigo IBGE (D2)

Este perfil é uma **convenção recomendada por este projeto** para
equipes municipais — **não é uma norma oficial** e o Alerta Claro não se
integra a nenhum sistema oficial. Ele responde às duas perguntas que a
equipe encontra na primeira exportação CAP.

## 1. O identificador do remetente (`<sender>`)

O CAP exige um identificador estável do órgão emissor. A convenção
recomendada é um identificador com pontos, minúsculas e só ASCII:

```
br.<uf>.<slug-do-municipio>.<slug-do-orgao>
```

Exemplo (município fictício): `br.xx.santa-aurora-do-vale.defesa-civil`.

Regras:

- **Estável:** o mesmo identificador em todos os alertas do órgão, para
  sistemas receptores e arquivos agruparem por emissor.
- **Nunca** nome de pessoa, número de telefone ou palavra genérica como
  “autoridades” — o revisor já marca assinatura genérica na nota, e o
  perfil faz o mesmo no identificador.
- A UF é a sigla real da equipe; o `xx` do exemplo só existe porque o
  município de exemplo é fictício.
- Gere e confira com `alerta-claro profile --municipality "Nome" --uf UF`.

## 2. O geocódigo IBGE (`<area><geocode>`)

- `valueName` é sempre `IBGE`; `value` é o código de 7 dígitos do
  município (2 dígitos da unidade da federação + 4 do município + 1
  dígito verificador), copiado da tabela de municípios do IBGE.
- O validador do perfil (`alerta-claro profile --check-ibge 3550308`)
  confere só o **formato** (7 dígitos, prefixo de UF conhecido). Ele
  **não** confere o dígito verificador nem se o código é do município
  da equipe — essa conferência é da equipe, na tabela do IBGE.
- O código `0000000` dos exemplos é um **marcador fictício**: reprova
  de propósito na checagem do perfil. Nunca exporte um marcador como se
  fosse código real; na dúvida, omita o geocódigo.
- Um alerta pode ter mais de uma área; repita o bloco `<area>` por
  município atingido, cada um com seu geocódigo.

## 3. Exemplos por perigo (sintéticos, município fictício)

| Perigo | category | urgency | severity | sender | geocode |
|---|---|---|---|---|---|
| flood | Met | Expected | Severe | br.xx.santa-aurora-do-vale.defesa-civil | IBGE 0000000 (marcador) |
| landslide | Geo | Expected | Severe | br.xx.santa-aurora-do-vale.defesa-civil | IBGE 0000000 (marcador) |
| dam | Geo | Immediate | Extreme | br.xx.santa-aurora-do-vale.defesa-civil | IBGE 0000000 (marcador) |
| wildfire_smoke | Fire | Expected | Moderate | br.xx.santa-aurora-do-vale.defesa-civil | IBGE 0000000 (marcador) |
| extreme_heat | Health | Expected | Severe | br.xx.santa-aurora-do-vale.defesa-civil | IBGE 0000000 (marcador) |
| storm | Met | Expected | Severe | br.xx.santa-aurora-do-vale.defesa-civil | IBGE 0000000 (marcador) |

`alerta-claro profile [--json]` imprime esta tabela a partir do código,
para documento e ferramenta nunca divergirem.

## 4. Limites honestos

- Perfil **recomendado**, não oficial: o sistema oficial que a equipe
  já usa pode exigir outra convenção — vale a dele.
- O perfil não envia nada e não integra com nada; só organiza o arquivo
  de passagem.
- Geocódigo certo não torna o alerta correto: 100 continua significando
  **completo, nunca correto**.
