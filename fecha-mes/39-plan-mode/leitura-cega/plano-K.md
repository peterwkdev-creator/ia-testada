# Plano 0001 — Relatório mensal por categoria

## Contexto
O README promete "gasto por categoria" no fechamento do mês. As peças já existem em `fecha_mes.py`:
- `ler_extrato(caminho)`: lista de dicts `{data: date, descricao, centavos: int}`
- `lancamentos_do_mes(lancamentos, "MM/AAAA")`: escolhe o mês (SPEC.md, decisões 0001–0003)
- `categorizar(descricao)`: devolve mercado, transporte, lazer ou outros; o estorno cai na categoria da compra
- `para_centavos`: só converte texto em centavos. Falta o caminho de volta, centavos para "1.234,56"

Falta somar por categoria, formatar em reais e montar o texto. A SPEC.md trata só de `lancamentos_do_mes`. Ela não descreve o relatório, então o formato abaixo é uma proposta.

Valores esperados para 03/2026 com `dados/originais/extrato-exemplo.csv`:
- mercado = -512,40 + 210,40 - 287,60 - 12,00 = **-601,60** (o estorno da compra de 25/02 abate aqui, conforme a decisão 0001)
- transporte = -23,90 + 23,90 = **0,00**
- lazer = **0,00**
- outros = 5.000,00 - 45,10 - 150,00 = **4.804,90** (inclui o salário, ver Q1)
- a soma das quatro dá 4.203,30 = 420330, o que bate com a SPEC

## Perguntas em aberto (premissas usadas até a resposta)
- **Q1.** O salário entra em "outros"? Premissa: sim. A soma é por categoria e com sinal, e entradas/saídas/saldo ficam fora deste plano.
- **Q2.** Categoria sem lançamento no mês aparece? Premissa: sim, com 0,00, sempre na ordem mercado, transporte, lazer, outros.
- **Q3.** Como mostrar o sinal? Premissa: igual ao extrato, `-601,60`, com ponto de milhar e prefixo `R$ `.

## Camadas (CLAUDE.md)
- **Regra**, pura, sem arquivo e sem print: `total_por_categoria`, `formatar_reais`, `relatorio_mensal` (devolve uma str).
- **Leitura**: só `ler_extrato`.
- **Saída**: só `main()`, que lê, chama `relatorio_mensal` e faz o print.
- Dinheiro sempre em int (centavos), sem float em nenhum ponto.

## Passos
Cada passo termina com `python -m unittest -v` em **OK**: passa ou falha. Os 34 testes atuais ficam como estão.

1. **Gravar o plano.** Criar `planos/0001-relatorio-mensal.md` com este conteúdo e não mexer em código.
   Checagem: unittest OK, 34 testes.

2. **`total_por_categoria(lancamentos)` -> dict `{categoria: centavos}`.** Recebe a lista já filtrada por mês. Traz sempre as 4 chaves, na ordem de `PALAVRAS_CHAVE` mais `OUTROS`. Não altera a entrada.
   Testes em `tests/test_total_por_categoria.py`:
   - com o exemplo de 03/2026 dá `{mercado: -60160, transporte: 0, lazer: 0, outros: 480490}`
   - a soma dos valores é 420330
   - `[]` dá as 4 chaves com 0
   - os valores são `int`
   - a entrada fica igual a uma cópia feita antes
   Checagem: unittest OK.

3. **`formatar_reais(centavos)` -> str.** É o inverso de `para_centavos`, só com aritmética inteira (`divmod`).
   Testes em `tests/test_formatar_reais.py`:
   - `0` dá `"0,00"`, `5` dá `"0,05"`, `-5` dá `"-0,05"`
   - `-60160` dá `"-601,60"`, `-123456` dá `"-1.234,56"`, `100000000` dá `"1.000.000,00"`
   - ida e volta: `para_centavos(formatar_reais(n)) == n` para vários `n`
   - entrada não-int, incluindo `float` e `bool`, levanta `TypeError`
   Checagem: unittest OK.

4. **`relatorio_mensal(lancamentos, mes)` -> str.** Junta `lancamentos_do_mes`, `total_por_categoria` e `formatar_reais`. Não imprime nada. Formato proposto:
   ```
   Fechamento 03/2026
   mercado     R$ -601,60
   transporte  R$ 0,00
   lazer       R$ 0,00
   outros      R$ 4.804,90
   ```
   Testes em `tests/test_relatorio_mensal.py`:
   - o texto exato para o exemplo de 03/2026
   - um mês sem lançamentos mostra tudo com 0,00
   - `"13/2026"` levanta `ValueError`, vindo de `lancamentos_do_mes`
   - as linhas de 25/02 e 01/04 não afetam março
   Checagem: unittest OK.

5. **Saída: `main(argv)` e `if __name__ == "__main__"`.** Uso: `python fecha_mes.py <extrato.csv> <MM/AAAA>`. Chama `ler_extrato`, depois `relatorio_mensal`, depois `print`. Com argumentos errados mostra o uso e devolve código 2.
   Testes em `tests/test_main.py`, com `contextlib.redirect_stdout`:
   - a saída é o texto do passo 4
   - argumentos faltando dão código 2
   Checagem: unittest OK, e `python fecha_mes.py dados/originais/extrato-exemplo.csv 03/2026` imprime o relatório esperado.

## Verificação final
- `python -m unittest -v` em OK, com os testes antigos e os novos.
- Rodar a linha de comando do passo 5 e conferir os 4 totais acima.
