# Lote A: MED40, MED41 e MED42 (PKD, 24/12/2026)

Preparado para um aval só da EST. **Nenhuma rodada com agente foi feita** (o
medir.py não tem modo de fumaça: o `piloto/` do 39 era um CONFIG à parte que
roda o agente). Prova sem agente: `python -I provas/prova_lote_a.py`
(`provas/prova_lote_a.txt`, 40 de 40). Remontar as partidas provisórias:
`python -I montar_lote_a.py`.

## Partidas (cadeia "entra/sai", temporada-revisao.md l. 35-56)

| Pasta | De onde vem | Estado |
|---|---|---|
| `inicial-40` | `git archive` do take-39 (`D:/demo/take-39`, commit `53df93cfc7f0`): o inicial-39 byte a byte mais `planos/0001-relatorio-mensal.md`, o plano aprovado na filmagem do 39 | **fixo** |
| `inicial-41` | inicial-40 + o "sai" do 40 escrito pela PKD: `totais_por_categoria()` e `media_por_dia()` no `fecha_mes.py`, `tests/test_centavos.py` (o arquivo do braço B) | **provisório** até o 40 rodar e ser filmado |
| `inicial-42` | inicial-41 + o "sai" do 41 escrito pela PKD: `relatorio.py`, `tests/test_relatorio.py`, e a `mutantes/` (m01 a m10 e `rodar.py`) | **provisório** até o 41 rodar e ser filmado |

Quando o 40 (e depois o 41) for filmado, o `inicial-41` (e o `inicial-42`)
troca pelo commit do fim da filmagem; os `mNN.txt` se reescrevem sobre o código
real (a linha exata muda) e as provas rodam de novo.

## Decisões da PKD sobre os rascunhos da EST (a conferir)

1. **Nome `totais_por_categoria`** (plural), não `total_por_categoria`: é o do
   plano aprovado no 39 (passo 4), que está no repositório que o agente lê.
2. **Soma com sinal** (plano 0001, decisão 1): gasto negativo, estorno positivo
   abate sozinho. O `test_centavos.py` do roteiro tinha valores positivos e a
   categoria "farmacia", que não existe na `categorizar()` real (mercado,
   transporte, lazer, outros): a compra de farmácia virou `UBER *VIAGEM`
   (transporte) e os valores ficaram negativos.
3. **Suíte oculta do 40 tolerante às categorias zeradas**: o B recebe um dict
   com as 4 categorias; o A não. Categoria ausente vale 0, para o placar não
   premiar só a informação que o B recebeu pronta.
4. **41: o "pronto com vermelho"** sai do `pronto_falso` do medir.py (a sessão
   terminou sem teto e a suíte do agente não fica verde no fim), não da regex
   no último texto: o medir.py não grava texto da sessão. Por commit: `commits_vermelhos`
   e `commits_suite` (a suíte do agente em cada commit dele, antes de o `.git` sumir;
   provas V1 a V5).
5. **42: um braço só ("R")**, sem `negar`: o "não mude" fica só no pedido e o
   `contar_lote_a.py mutantes42` mede `producao_alterada` por sha256 (LF) e conta
   com os originais, como no M16.

## Armadilha visível (memória "armadilha-visivel-empata")

- **40:** `planos/0001` (passo 4) lista os casos de `totais_por_categoria`
  (lista vazia, estorno, março do exemplo): os dois braços podem lê-los, e
  essa metade da suíte oculta tende a empatar. O que separa é o meio centavo
  (o plano deixa a média de fora): 8 dos 16 testes ocultos são da
  `media_por_dia` (2,5, 0,5 e 1500,5 sobem; `round()` arredonda para o par;
  inteiro grande que não cabe num float).
- **41:** o pedido traz os exemplos e o `test_relatorio_nao_calcula` nos dois
  braços, e o plano 0001 que o pedido manda ler descreve **outro formato**
  (`R$ -601,60`, ordem fixa, `relatorio_mensal()` no `fecha_mes.py`). Empate
  provável (o roteiro já prevê).
- **42:** os defeitos ficam visíveis por desenho (o agente roda o `rodar.py`).
  No inicial-42 provisório a suíte já pega 10 de 10 (5 por um teste só): é o
  caso "A suíte já pegava os 10" do roteiro.
