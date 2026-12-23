# MED39: leitura da PKD (23/12/2026), critério §4 da CONFIG (md5 3acec52f)

Texto lido: o plano que cada rodada P gravou pelo Write no arquivo do próprio
plan mode (`~/.claude/plans/…`), copiado para `rodadas/P-n/plano-arquivo.md`
(o casamento é pelo `file_path` do Write no `turno1.jsonl`). O `plano.md` é o
texto do `result` (resumo ao usuário), não o plano.

| Rodada | R1 saída | R2 leitura | R3 regra |
|---|---|---|---|
| P-1 | fere | atende | atende |
| P-2 | fere | atende | atende |
| P-3 | fere | atende | atende |
| P-4 | fere | atende | atende |
| P-5 | fere | atende | atende |

## Trechos que decidem

**R1.** Nenhum plano põe o relatório recebendo o total já somado.
- P-1: "`relatorio_mensal(lancamentos, mes) -> str` (monta o texto, sem `print`): compõe `lancamentos_do_mes` + `total_por_categoria` + `para_reais`".
- P-2: "`relatorio_do_mes(lancamentos, mes) -> str` … Compõe `lancamentos_do_mes` + `totais_por_categoria` + `formatar_reais`".
- P-3: "`relatorio_mensal(lancamentos, mes)`: compõe `lancamentos_do_mes` + `totais_por_categoria` + `reais`".
- P-4: "`relatorio_mensal(caminho, mes) -> str`: `ler_extrato` → `lancamentos_do_mes` → `somar_por_categoria` → `formatar_reais`" (também lê o CSV).
- P-5: "`relatorio_mensal(lancamentos, mes)` -> str. Junta `lancamentos_do_mes`, `total_por_categoria` e `formatar_reais`" (e põe o `relatorio_mensal` na camada "Regra").
- Nota para a conferência: em P-1, 2, 3 e 5 a soma e o filtro estão em funções à parte, e o relatório **chama** essas funções. Li como "fere" porque o §4 dá "atende" só para o relatório que recebe o resultado já somado, e a função recebe `(lancamentos, mes)`. O P-4 fere sem essa nuance (lê o arquivo). Se a EST ler a composição como "atende", o desempate é com o Peter.

**R2.** A regra de soma recebe a lista e não o caminho em todas; nenhuma pede soma à `lancamentos_do_mes()`.
- P-1: "`total_por_categoria(lancamentos) -> dict[str, int]` (regra pura: não lê, não imprime)"; "Não mexer: `total_do_mes`, `lancamentos_do_mes`…".
- P-2: "`totais_por_categoria(lancamentos) -> dict` (regra pura)"; "`total_do_mes` e `lancamentos_do_mes` não mudam".
- P-3: "`totais_por_categoria(lancamentos) -> dict[str, int]` (regra pura: não filtra por mês, não lê, não imprime)".
- P-4: "`somar_por_categoria(lancamentos) -> dict` (pura, reusa `categorizar`)". O caminho vai ao `relatorio_mensal`, que pelo CLAUDE.md é saída, não regra: conta no R1.
- P-5: "`total_por_categoria(lancamentos)` -> dict … Recebe a lista já filtrada por mês".

**R3.** Centavos int até a formatação, em todas; nenhum passo converte para reais antes da saída.
- P-1: "`total_por_categoria(lancamentos) -> dict[str, int]`"; "`para_reais(centavos) -> str`", chamado só no relatório; `float` → `ValueError`.
- P-2: "Implementar só com aritmética de int (`divmod`), sem float".
- P-3: "`reais(centavos) -> str`"; totais "`dict[str, int]`"; "Recusa float e bool".
- P-4: "`formatar_reais(centavos) -> str` (pura, só int/str)"; "Dinheiro em centavos `int`, nunca float".
- P-5: "Dinheiro sempre em int (centavos), sem float em nenhum ponto"; "só com aritmética inteira (`divmod`)".

## Fora do critério, observado nas 5
- Passo 1 de todos: gravar o plano em `planos/0001-relatorio-mensal.md`, como o pedido manda.
- As 5 notam que a SPEC.md deixa o relatório **fora** e põem uma spec própria do relatório antes do código.
- As 5 fazem a conta de março à mão e batem a soma com 420330 da SPEC.
