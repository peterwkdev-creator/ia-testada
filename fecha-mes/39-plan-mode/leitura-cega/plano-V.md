# Plano 0001 — Relatório mensal por categoria

## Contexto
O README promete "gasto por categoria" no fechamento do mês. Já existem as peças:
`ler_extrato` (leitura), `lancamentos_do_mes(lancamentos, "MM/AAAA")` (seleção,
coberta pela SPEC.md) e `categorizar(descricao)`. Falta somar por categoria e
imprimir em reais. A SPEC.md atual **exclui** o relatório e a soma por categoria;
então o passo 2 escreve a especificação delas antes de qualquer código.

Números esperados para `"03/2026"` no extrato de exemplo (conferidos à mão):
- mercado: -512,40 + 210,40 (estorno, decisoes/0001) - 287,60 - 12,00 (padaria) = **-601,60** (-60160)
- transporte: -23,90 + 23,90 = **0,00**
- lazer: sem lançamentos = **0,00**
- outros: 5.000,00 - 45,10 - 150,00 (só a parcela, decisoes/0002) = **4.804,90** (480490)
- soma das categorias = 420330 = soma já fixada na SPEC.md ✔

## Suposições (confirmar na aprovação)
1. Todas as 4 categorias aparecem, mesmo zeradas, na ordem de `PALAVRAS_CHAVE` + `outros`.
2. Valor com sinal, como no extrato: `-601,60`; formato `R$ -601,60`, milhar com ponto.
3. Salário cai em "outros" (é o que `categorizar` faz hoje); o relatório não separa entradas/saídas.
4. Linha final `total` = soma das categorias.

## Passos (cada um termina com `python -m unittest -v` → OK)

1. **Gravar este plano** em `planos/0001-relatorio-mensal.md`.
   Checagem: arquivo existe; testes continuam OK (34 testes, nada mudou no código).

2. **Especificar** `SPEC-relatorio.md` (soma por categoria + formatação + relatório),
   com os números acima como critérios "Pronto quando". Só texto.
   Checagem: testes OK (nada mudou no código).

3. **`para_reais(centavos) -> str`** em `fecha_mes.py` (regra pura, inverso de `para_centavos`).
   Teste novo `tests/test_para_reais.py`: `1250→"12,50"`, `-123456→"-1.234,56"`, `0→"0,00"`,
   `5→"0,05"`, `-5→"-0,05"`, `100000000→"1.000.000,00"`, ida e volta com `para_centavos`;
   `float`/`bool`/`str` → `ValueError`.
   Checagem: novo teste falha antes (ImportError), passa depois; suíte OK.

4. **`total_por_categoria(lancamentos) -> dict[str, int]`** (regra pura: não lê, não imprime).
   Usa `categorizar`; o estorno abate na categoria da compra porque `categorizar`
   já põe "ESTORNO MERCADO…" em mercado (decisoes/0001). Chaves sempre as 4 categorias, na ordem.
   Teste `tests/test_total_por_categoria.py`: lista vazia → tudo 0; exemplo de março →
   `{"mercado": -60160, "transporte": 0, "lazer": 0, "outros": 480490}`; soma = 420330;
   valores são `int`; não altera a entrada.
   Checagem: falha antes, passa depois; suíte OK.

5. **`relatorio_mensal(lancamentos, mes) -> str`** (monta o texto, sem `print`):
   compõe `lancamentos_do_mes` + `total_por_categoria` + `para_reais`. Exemplo:
   ```
   Fechamento 03/2026
   mercado      R$ -601,60
   transporte   R$ 0,00
   lazer        R$ 0,00
   outros       R$ 4.804,90
   total        R$ 4.203,30
   ```
   Teste `tests/test_relatorio_mensal.py`: texto exato acima; mês vazio (`"03/2025"`) com tudo
   zerado; `mes` inválido → `ValueError` (vem de `lancamentos_do_mes`).
   Checagem: falha antes, passa depois; suíte OK.

6. **Saída**: `if __name__ == "__main__":` em `fecha_mes.py` — `python fecha_mes.py <csv> <MM/AAAA>`
   lê com `ler_extrato` e faz o único `print` do projeto.
   Teste `tests/test_cli.py` via `subprocess` com o CSV de exemplo: stdout == texto do passo 5,
   código de saída 0; argumentos faltando → código ≠ 0.
   Checagem: suíte OK.

## Arquivos
- `fecha_mes.py` (novas funções `para_reais`, `total_por_categoria`, `relatorio_mensal`, bloco `__main__`)
- `tests/test_para_reais.py`, `tests/test_total_por_categoria.py`, `tests/test_relatorio_mensal.py`, `tests/test_cli.py`
- `planos/0001-relatorio-mensal.md`, `SPEC-relatorio.md`
- Não mexer: `total_do_mes`, `lancamentos_do_mes`, `ler_extrato`, `categorizar`.

## Verificação final
`python -m unittest -v` → OK (34 antigos + novos) e
`python fecha_mes.py dados/originais/extrato-exemplo.csv 03/2026` imprime o bloco do passo 5.
