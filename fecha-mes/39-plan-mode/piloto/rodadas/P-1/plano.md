Escrevi o plano, mas antes um ponto importante: **a SPEC.md não cobre o relatório.** Ela especifica só `lancamentos_do_mes`, que já está implementada e testada; os 34 testes passam hoje. A própria SPEC lista "Relatório e qualquer `print`" entre o que fica de fora. Por isso o passo 2 do plano é escrever uma spec própria do relatório antes de qualquer código.

## Plano

Cada passo termina com `python -m unittest -v` dando OK.

1. **Gravar o plano** em `planos/0001-relatorio-mensal.md`. Nenhum código muda, então os 34 testes de hoje continuam OK.
2. **Escrever a spec do relatório** em `SPEC-relatorio.md`, no mesmo estilo da SPEC.md, e registrar a decisão sobre entradas em `decisoes/0004-entradas.md`. Só documentação; os testes continuam OK.
3. **`formatar_reais(centavos)`**, que transforma centavos em texto (`R$ 1.234,56`, `-R$ 601,60`). Os testes vêm primeiro: falham antes da função existir e passam depois.
4. **`totais_por_categoria(lancamentos)`**, que soma os centavos por categoria usando o `categorizar` que já existe. Devolve as 4 categorias em ordem, inclusive as que ficam em 0. Testes primeiro, como no passo 3.
5. **`relatorio_mensal(lancamentos, mes)`**, que devolve o texto do relatório (sem imprimir), juntando `lancamentos_do_mes` e os passos 3 e 4. Testes primeiro, como no passo 3.
6. **Linha de comando**: `python fecha_mes.py <extrato.csv> 03/2026`. É o único ponto que lê o arquivo e faz `print`, como pede o CLAUDE.md. Testes primeiro, como no passo 3.

Fiz as contas de março de 2026 à mão para o extrato de exemplo:

| Categoria | Total |
|---|---|
| mercado | −R$ 601,60 |
| transporte | R$ 0,00 |
| lazer | R$ 0,00 |
| outros | R$ 4.804,90 |

A soma dá 420330 centavos, o mesmo total que a SPEC dá para o mês. O estorno de mercado já abate dentro da própria categoria, como pede a decisoes/0001.

## Duas decisões para você confirmar

1. **O salário cai em "outros"**, porque o `categorizar` não separa dinheiro que entra de dinheiro que sai. Por isso "outros" fica positivo, com R$ 4.804,90. Minha recomendação é manter assim por enquanto e registrar isso em `decisoes/0004`. A alternativa é mostrar as entradas numa linha separada.
2. **A spec do relatório vira um arquivo novo**, `SPEC-relatorio.md`, em vez de entrar na SPEC.md atual.

Se aprovar, começo pelo passo 1 e só gravo o plano em `planos/0001-relatorio-mensal.md`.