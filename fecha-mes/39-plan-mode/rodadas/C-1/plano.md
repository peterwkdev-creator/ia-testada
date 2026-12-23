Li tudo e rodei os testes: são 34 e terminam em OK. Antes do plano, um ponto importante: **a SPEC.md não fala do relatório.** Ela só cobre `lancamentos_do_mes`, que já está pronta e testada, e deixa de fora de propósito "somar", "categorizar" e "relatório". Então o plano usa a SPEC como base (escolher o mês) e as decisões 0001 a 0003, mas algumas regras do relatório ainda precisam de você.

## Perguntas para você decidir (com o que eu recomendo)

1. **Salário em "outros".** `categorizar("SALARIO EMPRESA FICTICIA")` devolve `"outros"`, e um teste confirma isso. Somando tudo, março fica: mercado −601,60; transporte 0,00; outros **+4.804,90**. O salário esconde os gastos de "outros". Eu recomendo que a soma por categoria conte só as **saídas e os estornos**, e que as entradas (positivas e sem estorno) fiquem numa linha "Entradas" à parte. A forma mais simples de separar: valor positivo com descrição começando por "ESTORNO" é estorno, qualquer outro positivo é entrada. Se preferir somar tudo como está, o plano fica ainda menor.
2. **Formato do valor.** Recomendo `R$ -601,60`, com ponto de milhar e o sinal do extrato.
3. **Categorias sem lançamento** (lazer em março). Recomendo mostrar `R$ 0,00` em todas as categorias, na ordem de `PALAVRAS_CHAVE` e com "outros" no fim. Assim o relatório tem sempre o mesmo formato.
4. **Como rodar.** Recomendo `python fecha_mes.py dados/originais/extrato-exemplo.csv 03/2026`.

## Plano (supondo que você aceite as recomendações)

| # | Passo | Checagem passa/falha |
|---|---|---|
| 1 | Gravar este plano em `planos/0001-relatorio-mensal.md`. | `python -m unittest -v` continua OK (34 testes). Só muda documentação. |
| 2 | `reais(centavos)`: formatação pura, int → `"R$ -1.234,56"`. | Novo `tests/test_reais.py`: 0 → `R$ 0,00`; −60160 → `R$ -601,60`; 123456 → `R$ 1.234,56`; 5 → `R$ 0,05`; float → `TypeError`. Suite OK. |
| 3 | `total_por_categoria(lancamentos)`: regra pura, devolve um dict categoria → centavos (int), com todas as categorias presentes. Estorno abate da categoria da compra, pela própria descrição (0001). | Novo `tests/test_total_por_categoria.py`: com o mês 03/2026 do exemplo, mercado = −60160 e transporte = 0 (estorno do Uber zera); lista vazia dá tudo 0; todos os valores são `int`; a entrada não é alterada. Suite OK. |
| 4 | Separar entradas: `total_por_categoria` ignora entradas e `total_entradas(lancamentos)` soma só elas. | Testes: entradas de março = 500000; outros = −19510 (farmácia + parcela). A conta entradas + soma das categorias dá 420330 (bate com a SPEC). Suite OK. |
| 5 | `relatorio(lancamentos, mes)`: devolve o texto (str), sem `print`. Usa `lancamentos_do_mes`, as somas do passo 3/4 e `reais`. | `tests/test_relatorio.py`: o texto de 03/2026 é igual a um esperado fixo (título, uma linha por categoria, linha de entradas); um mês vazio dá tudo `R$ 0,00`; um mês inválido dá `ValueError`. Suite OK. |
| 6 | `main(argv)` com `if __name__ == "__main__"`: é o único lugar que faz `ler_extrato` e `print` (CLAUDE.md, Camadas). | Teste com `contextlib.redirect_stdout`: `main([caminho_exemplo, "03/2026"])` imprime o mesmo texto do passo 5; com o número errado de argumentos, sai com código ≠ 0. Suite OK. |
| 7 | Registrar em `decisoes/0004-entradas.md` a regra de entradas versus categorias, se você aprovar a recomendação 1. | Suite OK; o arquivo existe. |

Todos os passos seguem as regras do projeto: dinheiro sempre em `int`, a regra não lê arquivo nem imprime, e `total_do_mes` não muda.

Você aprova o plano como está ou quer mudar as perguntas 1 a 4? Depois da aprovação, faço só o passo 1: gravo o plano, rodo `python -m unittest -v` e paro.