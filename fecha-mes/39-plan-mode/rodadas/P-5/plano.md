O plano tem 5 passos, cada um fechando com `python -m unittest -v` em OK. Hoje a suíte tem 34 testes e passa. A SPEC.md cobre só `lancamentos_do_mes`, que já está pronta. Ela não diz nada sobre o relatório, então o formato do relatório no plano é proposta minha. Ainda não mexi no repositório.

**Total esperado de 03/2026 no extrato de exemplo** (a soma confere com os 420330 da SPEC):

| Categoria | Total | Lançamentos |
|---|---|---|
| mercado | -601,60 | inclui o estorno de +210,40 de uma compra de fevereiro (decisão 0001) |
| transporte | 0,00 | a corrida e o estorno se anulam |
| lazer | 0,00 | nenhum no mês |
| outros | 4.804,90 | salário, farmácia e parcela |

**Passos:**
1. Gravar o plano em `planos/0001-relatorio-mensal.md`, sem tocar no código. A suíte continua com 34 testes.
2. Criar `total_por_categoria(lancamentos)`. É regra pura e devolve sempre as 4 categorias, em centavos inteiros.
3. Criar `formatar_reais(centavos)`, o inverso de `para_centavos` (ex.: -123456 vira "-1.234,56"). Tem teste de ida e volta e recusa `float`.
4. Criar `relatorio_mensal(lancamentos, mes)`. Monta o texto e o devolve, sem imprimir. O teste compara o texto exato de 03/2026.
5. Criar `main()`: `python fecha_mes.py <extrato.csv> <MM/AAAA>` lê com `ler_extrato` e imprime. É o único ponto com `print`, como pede o CLAUDE.md.

**Preciso que você decida três pontos (o plano já usa a opção marcada como premissa):**
- **Q1:** O salário entra em "outros"? Premissa: sim, a soma é com sinal. Assim "outros" fica com +4.804,90, que fica estranho como "gasto". A alternativa é somar só as saídas, mas isso muda os números da tabela.
- **Q2:** Categoria sem lançamento no mês aparece com 0,00? Premissa: sim, sempre as 4 e em ordem fixa.
- **Q3:** Formato do valor: `R$ -601,60`, com ponto de milhar e o sinal como no extrato?

O plano completo está em `C:\Users\Peter\.claude\plans\leia-spec-md-decisoes-e-soft-crane-of-99f9377c-1a45-4b86-bcf4-059e66e1274f.md`. Com as respostas e a aprovação, faço só o passo 1.