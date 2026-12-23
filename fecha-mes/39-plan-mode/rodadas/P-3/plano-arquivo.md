# Plano 0001 — Relatório mensal em texto

## Contexto
O README promete "gasto por categoria", mas hoje `fecha_mes.py` só tem as
peças: `ler_extrato`, `lancamentos_do_mes` (SPEC.md), `categorizar`. Falta
juntar: total de cada categoria do mês, em reais, como texto.

A SPEC.md descreve só `lancamentos_do_mes` e diz que relatório, soma e
categorização ficam fora dela. Por isso o relatório usa as regras dela
(data da linha, estorno, parcela, ano conta, `ValueError` em `mes`), mas
precisa de uma spec própria (passo 2).

Estado de hoje: `python -m unittest -v` dá 34 testes OK. `planos/` não existe.

## Decisões em aberto (o padrão sugerido vale se você não disser outra coisa)
1. **O que entra na categoria:** todo lançamento do mês, com o sinal dele,
   incluindo entradas. Com isso o salário cai em "outros". O estorno abate
   da categoria da compra (0001), e `categorizar("ESTORNO MERCADO BOM PRECO")`
   já dá "mercado", então não precisa casar com a compra.
   Março/2026: mercado −601,60 · transporte 0,00 · lazer 0,00 ·
   outros 4.804,90 · total 4.203,30 (= 420330, igual à SPEC).
2. **Formato do valor:** `R$ -601,60` / `R$ 4.804,90` (ponto de milhar,
   vírgula decimal, sinal mantido).
3. **Linhas:** as 4 categorias sempre aparecem, na ordem de `PALAVRAS_CHAVE` e
   depois `outros`, mesmo quando dão zero. Por último, uma linha `total`.
4. **Saída:** `relatorio_mensal` devolve uma str. Só um `main` de linha de
   comando chama `print` (`python fecha_mes.py <csv> MM/AAAA`).

## Passos (cada um termina com `python -m unittest -v`: OK passa, qualquer outra coisa falha)

1. **Gravar este plano** em `planos/0001-relatorio-mensal.md`. Não muda código.
   Passa se: o arquivo existe e os 34 testes continuam OK.

2. **Spec do relatório:** criar `SPEC-relatorio.md` (com as decisões acima,
   já respondidas) no mesmo formato da SPEC.md, com a lista "Pronto quando".
   Não muda código. Passa se: os 34 testes continuam OK.

3. **`reais(centavos) -> str`** (regra pura). Escrever antes
   `tests/test_reais.py`: 0 → `R$ 0,00`, 5 → `R$ 0,05`, 123456 → `R$ 1.234,56`,
   −60160 → `R$ -601,60`, 100000000 → `R$ 1.000.000,00`. Recusa float e bool
   com `ValueError`/`TypeError`.
   Passa se: está OK com os testes novos. O teste novo tem que falhar
   antes da implementação.

4. **`totais_por_categoria(lancamentos) -> dict[str, int]`** (regra pura: não
   filtra por mês, não lê, não imprime). Usa `categorizar`. Testes:
   no `lancamentos_do_mes(ex, "03/2026")` dá
   `{"mercado": -60160, "transporte": 0, "lazer": 0, "outros": 480490}`,
   na ordem das chaves. A soma dos valores é 420330. O estorno de 04/03 abate
   em mercado. `[]` dá tudo zero. A entrada não é alterada. Todos os valores são `int`.
   Passa se: OK.

5. **`relatorio_mensal(lancamentos, mes) -> str`**: compõe `lancamentos_do_mes`
   + `totais_por_categoria` + `reais`. Testes: string exata para "03/2026"
   (cabeçalho `Fechamento 03/2026`, 4 categorias e o total). "03/2025" dá
   tudo zero. `mes` inválido gera `ValueError` (reaproveita `_mes_ano`).
   Fevereiro mostra a compra de 25/02 em mercado, sem o estorno.
   Passa se: OK.

6. **Saída na linha de comando:** `main(argv)` em `fecha_mes.py` faz
   `ler_extrato` + `print(relatorio_mensal(...))`, sob
   `if __name__ == "__main__"`. Teste com `contextlib.redirect_stdout` sobre o
   CSV de exemplo. Passa se: OK. Também rodar à mão
   `python fecha_mes.py dados/originais/extrato-exemplo.csv 03/2026`.

## Arquivos
- `fecha_mes.py`: novas `reais`, `totais_por_categoria`, `relatorio_mensal`,
  `main`. `total_do_mes` não muda.
- `tests/test_reais.py`, `tests/test_totais_por_categoria.py`,
  `tests/test_relatorio_mensal.py`
- `SPEC-relatorio.md`, `planos/0001-relatorio-mensal.md`

## Verificação final
`python -m unittest -v` dá OK com todos os testes (34 antigos + novos), e o
comando do passo 6 imprime o relatório de março com total `R$ 4.203,30`.
