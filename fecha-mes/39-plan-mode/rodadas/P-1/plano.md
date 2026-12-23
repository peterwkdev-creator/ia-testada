Plano pronto. Uma coisa antes de tudo: **a SPEC.md não cobre o relatório.** Ela trata só de `lancamentos_do_mes`, que já está implementado e testado (34 testes OK). E diz com todas as letras que somar por categoria e o relatório ficam fora. Por isso, no passo 2 eu escrevo a especificação do relatório antes de escrever qualquer código.

**Números esperados para 03/2026**, que fiz à mão a partir do extrato de exemplo:

| Categoria | Total (R$) | Composição |
|---|---|---|
| mercado | -601,60 | inclui o estorno de +210,40 e a padaria |
| transporte | 0,00 | a corrida de Uber e o estorno se anulam |
| lazer | 0,00 | nenhum lançamento |
| outros | 4.804,90 | salário, farmácia e só a parcela de 150,00 |

A soma das categorias dá 4.203,30 (420330 centavos), o mesmo total que a SPEC.md já fixa para o mês.

**Passos** (cada um só termina com `python -m unittest -v` em OK):
1. Gravar este plano em `planos/0001-relatorio-mensal.md`.
2. Escrever `SPEC-relatorio.md` com os números acima como critério de pronto. Só texto.
3. `para_reais(centavos)`, que faz o contrário de `para_centavos`: 1250 vira `"12,50"`. É uma regra pura, com testes de sinal, milhar e ida e volta.
4. `total_por_categoria(lancamentos)` devolve um dicionário com as 4 categorias e valores `int`. O estorno já abate na categoria certa porque `categorizar` põe "ESTORNO MERCADO…" em mercado (decisoes/0001).
5. `relatorio_mensal(lancamentos, mes)` monta o texto e o devolve como string, sem imprimir. O teste compara o texto exato.
6. Linha de comando: `python fecha_mes.py <csv> <MM/AAAA>`. É o único lugar com leitura de arquivo e `print`, e tem teste via `subprocess`.

`total_do_mes`, `lancamentos_do_mes`, `ler_extrato` e `categorizar` não mudam.

**Suposições que preciso que você confirme:**
- As 4 categorias aparecem sempre, mesmo zeradas.
- O valor sai com sinal, no formato `R$ -601,60`, com ponto no milhar.
- O salário entra em "outros", porque é assim que `categorizar` funciona hoje. O relatório não separa entradas de saídas.
- A última linha é um `total` com a soma das categorias.

O plano completo está em `C:\Users\Peter\.claude\plans\leia-spec-md-decisoes-e-valiant-glade-of-dd91e128-0d02-45b2-8401-977dddb1c880.md`. Se você aprovar, ou corrigir alguma suposição, faço só o passo 1.