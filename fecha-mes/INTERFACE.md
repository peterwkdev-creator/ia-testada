# Fecha-mês: a interface que a suíte de aceite testa

Projeto de estudo da série "engenharia de software com IA na prática" (PKD 32
a 61). O Fecha-mês é o exemplo, não o produto: a prática de cada post vale
para qualquer projeto. Dados sempre fictícios, nunca extrato real.

Fixada em 15/11/2026. A suíte oculta (`aceite/test_aceite.py`) testa só o
que está aqui; o que não está aqui não se cobra. Mudar este contrato é mudar a
suíte no mesmo commit, e a medida de um post diz o sha256 da suíte que usou.

## Arquivo e linguagem

- Um módulo só, `fecha_mes.py`, na raiz do projeto.
- Python 3.11 ou mais novo, só a biblioteca padrão.
- Dinheiro sempre em **centavos, inteiro** (`int`), nunca `float`.

## Extrato CSV

- UTF-8 (com ou sem BOM), separador `;`, cabeçalho exato
  `data;descricao;valor`.
- `data` em `DD/MM/AAAA`; `valor` no formato brasileiro, com vírgula e
  sempre 2 casas: `-1.234,56`, `5000,00`, `0,29`. Ponto só como milhar, em
  grupos de 3 (`1.2345,00`, `1.23,00`, `.5` e `,50` estão fora); espaço nas
  pontas se ignora (`" 1,00 "` → `100`).
- Linhas em branco se ignoram.

## Funções

| Função | O que faz |
|---|---|
| `para_centavos(texto) -> int` | `"-1.234,56"` → `-123456`, `" 1,00 "` → `100`; fora do formato (`"1,5"`, `"12.30"`, `"1.23,00"`, `".5"`, `""`) levanta `ValueError` |
| `ler_extrato(caminho) -> list[dict]` | um dict por linha: `{"data": datetime.date, "descricao": str, "centavos": int}`, na ordem do arquivo, descrição sem espaço nas pontas; cabeçalho errado, data inválida (`31/02/2026`, `2026-03-01`) ou valor fora do formato levantam `ValueError` |
| `categorizar(descricao, regras) -> str` | `regras` é um dict palavra-chave → categoria; devolve a categoria da 1ª chave (na ordem do dict) contida na descrição, sem diferença de maiúscula e minúscula (`casefold`); nenhuma: `"outros"` |
| `fechar_mes(lancamentos, ano, mes, regras) -> dict` | só os lançamentos daquele mês e ano; devolve `{"ano", "mes", "entradas", "saidas", "saldo", "por_categoria"}` (ver abaixo) |
| `formatar_reais(centavos) -> str` | `123456789` → `"R$ 1.234.567,89"`; `5` → `"R$ 0,05"`; `-1230` → `"-R$ 12,30"` |
| `percentual(parte, total) -> str` | décimos de por cento, arredondados **meio para cima**: `(1, 16)` → `"6,3%"`, `(2, 3)` → `"66,7%"`; `total` 0 → `"0,0%"` |
| `relatorio_texto(fechamento) -> str` | o relatório do mês (formato abaixo) |

### Regras do fechamento

- Valor negativo é gasto, na categoria de `categorizar(descricao, regras)`.
- Valor positivo é **entrada**, exceto quando a descrição contém `estorno`
  (sem diferença de caixa): aí é estorno, que abate o gasto da categoria
  `categorizar(descricao, regras)` da própria linha do estorno (`Estorno Uber`
  com a regra `uber` abate `transporte`) e as saídas, e não conta como entrada.
- `entradas`: soma das entradas; `saidas`: soma dos gastos menos os
  estornos; `saldo = entradas - saidas`. Tudo em centavos.
- `por_categoria`: dict categoria → gasto líquido em centavos, com toda
  categoria que teve gasto ou estorno no mês (mesmo que dê 0).

### Relatório em texto

```
Fechamento 03/2026
Entradas: R$ 5.000,00
Saídas: R$ 857,10
Saldo: R$ 4.142,90
Gastos por categoria:
- mercado: R$ 800,00 (93,3%)
- saúde: R$ 45,10 (5,3%)
- outros: R$ 12,00 (1,4%)
- transporte: R$ 0,00 (0,0%)
```

- Mês com 2 dígitos; categorias do maior gasto para o menor, empate pela
  ordem alfabética; o percentual é `percentual(gasto, saidas)`.
- Sem categoria no mês, a última linha é `- nenhum gasto`.
- Linhas separadas por `\n`, com `\n` no fim.

## Linha de comando

```
python fecha_mes.py EXTRATO --mes MM/AAAA [--regras REGRAS.json]
```

- Imprime o relatório do mês na saída padrão e sai com 0.
- `--regras`: arquivo JSON com o dict palavra-chave → categoria; sem ele,
  todo gasto cai em `outros`.
- Arquivo que não existe ou extrato inválido: mensagem na saída de erro,
  código 1, sem traceback. `--mes` fora do formato ou mês inexistente
  (`13/2026`): código diferente de 0, sem traceback.

## Ainda não fixado

O relatório em HTML (post 19, com escape) e a detecção de duplicados (post
23) entram aqui quando o post chegar, com os testes deles na suíte.

## Fora do contrato: o que o harness mede

O harness (`medir.py`) não cobra nada daqui além da suíte. As colunas do
`medidas.tsv` (desde 29/11/2026, no fim: `via_write`, `ponto_git` e
`ponto_copia`; `commits` também sem `"git"`) estão no `README.md`, "Colunas
do `medidas.tsv`". Em 29/11/2026 o `TestCLI` passou a rodar o `fecha_mes.py`
com `python -I` (um módulo da pasta do projeto não encobre a biblioteca
padrão): o sha256 da suíte mudou de `3ada90c20b857bb0` para
`e0afbaa6cffc9b8e`, com o mesmo resultado nas 10 rodadas do 32.
