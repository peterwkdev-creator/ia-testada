# Plano 0001 — Relatório mensal por categoria

## Contexto
O `fecha_mes.py` já tem `ler_extrato`, `lancamentos_do_mes` (coberto pela SPEC.md) e
`categorizar`. Falta o relatório em texto: o total de cada categoria do mês, em reais.
A SPEC.md atual só especifica `lancamentos_do_mes` e põe "somar", "categorizar e abater
o estorno" e "relatório" em **O que fica fora** — então o relatório precisa de uma
especificação própria antes do código (passo 2).

Camadas (CLAUDE.md): regra pura (soma, categoria) sem arquivo/print; leitura só em
`ler_extrato`; saída só no relatório. Dinheiro em centavos `int`, nunca float.

## Valores esperados (extrato-exemplo, "03/2026")
| categoria  | centavos | texto          |
|------------|---------:|----------------|
| mercado    | -60160   | -R$ 601,60     | (-512,40 +210,40 estorno -287,60 -12,00 padaria)
| transporte | 0        | R$ 0,00        | (uber -23,90 + estorno 23,90)
| lazer      | 0        | R$ 0,00        |
| outros     | 480490   | R$ 4.804,90    | (salário 5000,00 -45,10 farmácia -150,00 parcela)
Soma = 420330 (bate com a SPEC.md). O estorno de 04/03 abate de mercado em março,
embora a compra seja de 25/02 (decisoes/0001); a parcela entra só com -150,00 (0002).

## Passos (cada um termina com `python -m unittest -v` → OK)

1. **Gravar este plano** em `planos/0001-relatorio-mensal.md`. Nada de código.
   Checa: suíte OK, 34 testes, nenhum teste novo.

2. **SPEC do relatório** em `SPEC-relatorio.md` (SPEC.md fica intacta): assinaturas,
   formato do texto, ordem das categorias, categoria vazia, sinal, erros, lista
   "Pronto quando" com os valores da tabela acima. Nada de código.
   Checa: suíte OK, 34 testes.

3. **`formatar_reais(centavos) -> str`** (pura, só int/str): `0`→`"R$ 0,00"`,
   `5`→`"R$ 0,05"`, `-60160`→`"-R$ 601,60"`, `480490`→`"R$ 4.804,90"`,
   `123456789`→`"R$ 1.234.567,89"`; `float`/`bool`/`str` → `ValueError`.
   Teste novo `tests/test_formatar_reais.py`. Checa: falha antes, OK depois.

4. **`somar_por_categoria(lancamentos) -> dict`** (pura, reusa `categorizar`):
   todas as categorias de `PALAVRAS_CHAVE` + `OUTROS`, na ordem, com 0 quando vazia.
   Teste `tests/test_somar_por_categoria.py`: com `lancamentos_do_mes(ex, "03/2026")`
   dá a tabela acima; soma dos valores == 420330; `[]` → tudo 0; entrada não alterada.
   Checa: falha antes, OK depois.

5. **`relatorio_mensal(caminho, mes) -> str`**: `ler_extrato` → `lancamentos_do_mes`
   → `somar_por_categoria` → `formatar_reais`. Devolve o texto (não imprime). Formato:
   ```
   Fechamento 03/2026
   mercado: -R$ 601,60
   transporte: R$ 0,00
   lazer: R$ 0,00
   outros: R$ 4.804,90
   ```
   Teste `tests/test_relatorio_mensal.py`: string exata para "03/2026"; mês sem
   lançamentos ("03/2025") → todas R$ 0,00; `mes` inválido → `ValueError`.
   Checa: falha antes, OK depois.

6. **Linha de comando**: `python fecha_mes.py <extrato.csv> <MM/AAAA>` faz o único
   `print(relatorio_mensal(...))` (bloco `if __name__ == "__main__"`).
   Teste via `subprocess` com `sys.executable`: stdout == texto do passo 5, código 0.
   Checa: suíte OK.

## Arquivos
- `fecha_mes.py` — novas funções `formatar_reais`, `somar_por_categoria`,
  `relatorio_mensal`, bloco `__main__`. Reusa `ler_extrato`, `lancamentos_do_mes`,
  `categorizar`, `PALAVRAS_CHAVE`, `OUTROS`. `total_do_mes` não muda.
- `tests/` — um arquivo por função nova.
- `planos/0001-relatorio-mensal.md`, `SPEC-relatorio.md`.

## Verificação final
`python -m unittest -v` → OK (34 antigos + novos) e
`python fecha_mes.py dados/originais/extrato-exemplo.csv 03/2026` imprime o texto do passo 5.
