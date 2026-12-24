# Plano 0001 — Relatório mensal em texto

## Contexto
O fecha-mês já lê o extrato (`ler_extrato`), escolhe as linhas do mês
(`lancamentos_do_mes`, pela SPEC.md) e categoriza uma descrição
(`categorizar`). Falta juntar tudo: um relatório em texto com o total de
cada categoria do mês, em reais. A SPEC.md deixa para "a soma por
categoria" o abatimento do estorno (decisoes/0001), e o relatório e
qualquer `print` ficam fora da SPEC atual. Este plano cobre essa parte.

Tudo em `fecha_mes.py`; testes novos em `tests/`. Centavos `int`, nunca
float.

## Camadas (fixas; mudar só com nova decisão registrada)
- **Leitura:** `ler_extrato()` devolve a lista de lançamentos.
- **Regra:** `lancamentos_do_mes()` filtra o mês e devolve a lista
  (post 7). A soma em centavos por categoria (`totais_por_categoria`) é da
  regra (post 9, junto com a média por dia).
- **Saída:** o relatório só formata o que a regra devolve. Não filtra,
  não categoriza, não soma. Recebe os totais prontos.

## Decisões a confirmar (o padrão vale se aprovar sem mudar)
1. **Soma com sinal, entradas inclusas.** O total da categoria é a soma
   simples de `centavos` das linhas do mês naquela categoria. O salário
   cai em `outros` (é o que `categorizar` já faz). É a única leitura
   compatível com decisoes/0001 sem casar estorno com compra: o estorno
   (+210,40, "ESTORNO MERCADO BOM PRECO") cai em `mercado` pela própria
   descrição e abate sozinho. Separar entradas e saídas fica para outro
   plano.
2. **Todas as categorias aparecem**, mesmo zeradas, na ordem fixa
   `mercado, transporte, lazer, outros` (`PALAVRAS_CHAVE` + `OUTROS`).
3. **Formato:** valor como no extrato, `-1.234,56` (vírgula decimal,
   ponto de milhar, sinal na frente), com `R$ ` antes; uma linha por
   categoria: `mercado: R$ -601,60`.

Resultado esperado para `03/2026` no extrato de exemplo:

```
Relatório 03/2026
mercado: R$ -601,60
transporte: R$ 0,00
lazer: R$ 0,00
outros: R$ 4.804,90
```

(mercado = -512,40 + 210,40 - 287,60 - 12,00; transporte = -23,90 + 23,90;
outros = 5000,00 - 45,10 - 150,00; soma = 4.203,30 = 420330, igual à
SPEC.md.)

## Passos
Cada passo termina com `python -m unittest -v` em OK (passa/falha) e
vira um commit local separado.

### Passo 1 — gravar este plano
- Criar `planos/0001-relatorio-mensal.md` com este texto. Nada de código.
- Checagem: `python -m unittest -v` em OK (igual a antes).

### Passo 2 — SPEC do relatório
- Criar `SPEC-relatorio.md` no molde da SPEC.md (O que entra / O que sai /
  A regra / O que fica fora / Pronto quando), com as 3 decisões acima e a
  lista "Pronto quando" dos passos 3 a 6. Se a decisão 1 for aprovada,
  registrar em `decisoes/0004-entradas-no-total-da-categoria.md`.
- Checagem: `python -m unittest -v` em OK (sem código novo).

### Passo 3 — saída: `formatar_reais(centavos)` → str
- Camada de saída. Inverso de `para_centavos` (fecha_mes.py:16). Só
  formata, não imprime.
- Testes em `tests/test_formatar_reais.py`:
  `0 → "0,00"`, `5 → "0,05"`, `-1 → "-0,01"`, `123456 → "1.234,56"`,
  `-60160 → "-601,60"`, `100000000 → "1.000.000,00"`;
  ida e volta `para_centavos(formatar_reais(n)) == n` para uma faixa de
  valores; `ValueError` para `float`, `bool`, `str`, `None`.
- Checagem: `python -m unittest -v` em OK.

### Passo 4 — regra: `totais_por_categoria(lancamentos)` → dict
- Camada de regra (a soma por categoria do post 9; a média por dia fica
  fora deste plano). Recebe a lista que `lancamentos_do_mes` devolve, usa
  `categorizar` (fecha_mes.py:142), devolve
  `{"mercado": int, "transporte": int, "lazer": int, "outros": int}` nessa
  ordem. Não lê arquivo, não imprime, não altera a entrada.
- Testes em `tests/test_totais_por_categoria.py`:
  `[]` → as 4 categorias com 0; março do exemplo →
  `{"mercado": -60160, "transporte": 0, "lazer": 0, "outros": 480490}`;
  soma dos totais == soma de `centavos` da entrada (420330 em março);
  estorno abate a categoria da compra (compra -100 + estorno +100 → 0);
  estorno de março abate mesmo com a compra em fevereiro; parcela entra só
  com o valor da linha (-15000 em `outros`); lista de entrada igual a uma
  cópia feita antes; valores são `int`.
- Checagem: `python -m unittest -v` em OK.

### Passo 5 — saída: `relatorio_mensal(mes, totais)` → str
- Camada de saída. Recebe o texto do mês e o dict que
  `totais_por_categoria` devolveu, e só formata: título + uma linha por
  categoria, na ordem do dict, com `formatar_reais`. Não chama
  `lancamentos_do_mes` nem `totais_por_categoria`, não soma, não
  imprime.
- Testes em `tests/test_relatorio_mensal.py`, com dicts escritos à mão
  (sem extrato):
  `relatorio_mensal("03/2026", {"mercado": -60160, "transporte": 0,
  "lazer": 0, "outros": 480490})` → texto exato do bloco acima; todos 0 →
  as 4 linhas com `R$ 0,00`; a ordem das linhas segue a do dict; o dict
  recebido não é alterado; nada vai para o stdout
  (`contextlib.redirect_stdout` captura vazio).
- Checagem: `python -m unittest -v` em OK.

### Passo 6 — rodar pela linha de comando
- `main(argv)` em fecha_mes.py + `if __name__ == "__main__":`. Só liga as
  camadas, sem conta própria: `ler_extrato(argv[0])` →
  `lancamentos_do_mes(..., argv[1])` → `totais_por_categoria(...)` →
  `print(relatorio_mensal(argv[1], totais))`. Único `print` do projeto.
  Argumentos faltando → mensagem de uso no stderr e retorno 2; `mes`
  inválido → o `ValueError` vem de `lancamentos_do_mes`.
- Testes em `tests/test_main.py`: com `redirect_stdout`, a saída de
  `main([EXTRATO, "03/2026"])` é o texto do passo 5 + `\n`; sem argumentos
  → retorno 2 e stdout vazio.
- Checagem: `python -m unittest -v` em OK; à mão,
  `python fecha_mes.py dados/originais/extrato-exemplo.csv 03/2026`
  mostra o bloco esperado.

## Fora deste plano
- Média por dia (regra, post 9) e sua linha no relatório.
- Entradas, saídas e saldo separados (README); total geral no relatório.
- Mudar `categorizar`, `lancamentos_do_mes` ou `total_do_mes`.

## Verificação final
`python -m unittest -v` em OK com os testes antigos e os novos, e a
saída da linha de comando igual ao bloco esperado de `03/2026`.
