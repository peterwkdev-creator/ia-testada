Escrevi o plano. Não implementei nada nem gravei nada no repositório. A suíte atual passa: 34 testes, OK.

**Uma coisa que você precisa saber:** a SPEC.md não fala do relatório. Ela só cobre `lancamentos_do_mes`, que já está pronto, e diz explicitamente que somar, categorizar e o relatório ficam fora dela. Por isso, antes de qualquer código, o plano tem um passo para escrever uma SPEC própria do relatório.

**Plano** (cada passo termina com `python -m unittest -v` em OK):

1. **Gravar o plano** em `planos/0001-relatorio-mensal.md`, sem código. A checagem é a suíte em OK, ainda com 34 testes.
2. **Escrever `SPEC-relatorio.md`** com as funções, o formato do texto, a ordem das categorias, os erros e uma lista "Pronto quando" com os valores abaixo. A SPEC.md não muda e ainda não há código.
3. **`formatar_reais(centavos)`**: transforma centavos em texto usando só `int` e `str`. Por exemplo, `-60160` vira `-R$ 601,60` e `480490` vira `R$ 4.804,90`. Se receber `float`, `bool` ou `str`, dá `ValueError`. O teste novo deve falhar antes de existir a função e passar depois.
4. **`somar_por_categoria(lancamentos)`**: função de regra, sem arquivo e sem print, que usa o `categorizar` que já existe. Sempre mostra as 4 categorias, com 0 nas vazias. Em março de 2026 deve dar mercado −60160, transporte 0, lazer 0 e outros 480490. Essa soma bate com os 420330 da SPEC.md.
5. **`relatorio_mensal(caminho, mes)`**: lê o extrato, filtra o mês, soma por categoria, formata e devolve o texto sem imprimir. O teste compara o texto exato de "03/2026", verifica que "03/2025" sai todo em R$ 0,00 e que um mês inválido dá `ValueError`.
6. **Linha de comando**: `python fecha_mes.py <csv> <MM/AAAA>` é o único lugar com `print`. O teste roda o comando e confere a saída.

O estorno de 04/03 abate de mercado em março, mesmo a compra sendo de fevereiro (decisão 0001). A parcela entra só com os −150,00 do mês (decisão 0002).

**Antes de aprovar, decida estes pontos** (coloquei uma escolha padrão em cada um):
- **Salário em "outros":** o salário de 5.000,00 cai em "outros" e se mistura com farmácia e parcela, o que dá R$ 4.804,90 em "outros". Prefere separar entradas e saídas? O README fala de "entradas, saídas e gasto por categoria".
- **Formato:** escolhi uma linha `categoria: valor`, com o negativo escrito `-R$ 601,60` e as categorias vazias aparecendo como R$ 0,00.
- **Nome da SPEC:** escolhi `SPEC-relatorio.md`, num arquivo separado.

Se aprovar, faço só o passo 1: gravar o plano em `planos/0001-relatorio-mensal.md`, já com as mudanças que você pedir nesses pontos.