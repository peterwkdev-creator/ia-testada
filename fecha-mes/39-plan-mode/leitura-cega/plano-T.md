# Plano 0001 — Relatório mensal por categoria

## Contexto
O `fecha_mes.py` já tem as peças: `ler_extrato` (CSV → dicts com `data`,
`descricao`, `centavos`), `lancamentos_do_mes(lancamentos, "MM/AAAA")` (a
SPEC.md, já implementada e testada) e `categorizar(descricao)` (mercado,
transporte, lazer, outros). Falta juntar tudo num relatório em texto com o
total de cada categoria do mês, em reais. Hoje: 34 testes, OK.

**Atenção:** a SPEC.md cobre só `lancamentos_do_mes` e põe "relatório" e
"categorizar e abater o estorno" explicitamente **fora** dela. Então o
relatório segue a SPEC para *escolher* os lançamentos, e as decisões 0001–0003
para o resto. As regras novas (abaixo) ficam registradas numa SPEC própria no
passo 2.

## Regras assumidas (confirmar antes do passo 2)
1. Todas as 4 categorias aparecem, na ordem de `PALAVRAS_CHAVE` + `outros`,
   mesmo com total 0.
2. Total = soma dos `centavos` com sinal: gasto fica negativo, entrada positiva.
   O salário cai em `outros` (é o que `categorizar` faz hoje).
3. Estorno abate da categoria da compra (decisoes/0001) — já acontece, pois
   `categorizar("ESTORNO MERCADO ...")` dá `mercado`. Nada de casar com a compra.
4. Formato em reais: `R$ 1.234,56`, negativo `-R$ 601,60`, zero `R$ 0,00`.
5. Linha final `Total` (bate com a soma da SPEC: 420330).

Resultado esperado para `03/2026` no extrato de exemplo:

```
Fechamento 03/2026
mercado       -R$ 601,60
transporte       R$ 0,00
lazer            R$ 0,00
outros       R$ 4.804,90
Total        R$ 4.203,30
```
(mercado = -512,40 + 210,40 - 287,60 - 12,00; transporte = -23,90 + 23,90;
outros = 5000,00 - 45,10 - 150,00.)

## Passos (cada um termina com `python -m unittest -v` → OK)

### Passo 1 — Gravar este plano
- Criar `planos/0001-relatorio-mensal.md` com este conteúdo. Nada de código.
- Checagem: `python -m unittest -v` OK, ainda 34 testes; `git status` só mostra
  o arquivo novo.

### Passo 2 — SPEC do relatório
- Criar `specs/relatorio-mensal.md` (ou seção nova, se preferir) com as regras
  acima e uma lista "Pronto quando" igual aos testes dos passos 3–5.
- Checagem: unittest OK, 34 testes (só documento).

### Passo 3 — `formatar_reais(centavos) -> str` (regra pura)
- Testes novos em `tests/test_formatar_reais.py`: `0`→`R$ 0,00`, `5`→`R$ 0,05`,
  `123456`→`R$ 1.234,56`, `-60160`→`-R$ 601,60`, `100000000`→`R$ 1.000.000,00`;
  `ValueError` para float (`12.5`), `bool`, `str`, `None`.
- Implementar só com aritmética de int (`divmod`), sem float.
- Checagem: testes novos falham antes, passam depois; suíte toda OK.

### Passo 4 — `totais_por_categoria(lancamentos) -> dict` (regra pura)
- Usa `categorizar`; devolve dict com as 4 categorias, na ordem, valores int.
- Testes em `tests/test_totais_por_categoria.py`, com
  `lancamentos_do_mes(ler_extrato(exemplo), "03/2026")`:
  mercado `-60160`, transporte `0`, lazer `0`, outros `480490`;
  soma dos valores `== 420330`; `[]` → tudo 0; todos os valores são `int`;
  lista de entrada não alterada; estorno abate (sem a linha de 04/03 mercado
  seria `-81200`).
- Checagem: vermelho → verde; suíte OK.

### Passo 5 — `relatorio_do_mes(lancamentos, mes) -> str` (monta o texto)
- Compõe `lancamentos_do_mes` + `totais_por_categoria` + `formatar_reais`.
  Devolve a string; **não** imprime nem lê arquivo.
- Testes em `tests/test_relatorio_do_mes.py`: texto exato de `03/2026` acima;
  mês sem lançamento (`"03/2025"`) → tudo `R$ 0,00`; `ValueError` de `mes`
  inválido propaga (`"3/2026"`, `None`).
- Checagem: vermelho → verde; suíte OK.

### Passo 6 — Ponto de entrada (único `print`)
- `main(argv)` + `if __name__ == "__main__"`:
  `python fecha_mes.py dados/originais/extrato-exemplo.csv 03/2026`.
  Lê com `ler_extrato`, imprime `relatorio_do_mes`. Erro de uso → mensagem e
  código ≠ 0.
- Teste em `tests/test_main.py` com `contextlib.redirect_stdout(io.StringIO())`:
  saída igual ao texto do passo 5; argumentos faltando → `SystemExit` ≠ 0.
- Checagem: suíte OK + rodar o comando à mão e conferir o texto.

## Fora deste plano
`total_do_mes` e `lancamentos_do_mes` não mudam. Sem casar estorno com compra,
sem projetar parcelas, sem entradas/saídas/saldo separados (fica para outro
plano, se quiser).

## Arquivos
- `fecha_mes.py` (funções novas nos passos 3–6)
- `tests/test_formatar_reais.py`, `tests/test_totais_por_categoria.py`,
  `tests/test_relatorio_do_mes.py`, `tests/test_main.py`
- `planos/0001-relatorio-mensal.md`, `specs/relatorio-mensal.md`
