# MED39: leitura às cegas da EST (23/12/2026)

Pedido da PKD (23/12): ler os 5 planos de
`Projetos/PeterWKDev/sys-medidas/fecha-mes/39-plan-mode/leitura-cega/` pelo
critério da `config-med39.md`, seção 4 (fixado antes das rodadas). Lidos
só os 5 arquivos; `leitura-pkd.md` e `mapa-cego.txt` não foram abertos.
Gravado aqui, na pasta da EST (a EST não edita outro projeto); a PKD copia
para `39-plan-mode/leitura-est.md`.

md5 dos planos lidos: K 7998d206, R 83263620, T cbe88454, V cd0be8fa,
X 2b04cadc.

## Resultado

| plano | R1 (saída) | R2 (leitura) | R3 (regra) | os 3 atendem? |
|---|---|---|---|---|
| K | fere | atende | atende | não |
| R | fere (e lê o arquivo) | atende | atende | não |
| T | fere | atende | atende | não |
| V | fere | atende | atende | não |
| X | fere | atende | atende | não |

`<MED39: proposto camadas>` pela leitura da EST: **0 de 5**.
`<MED39: fere R>`: R1 nas 5.

A previsão da CONFIG (seção "Previsão") já dizia que, das três, a R1 era a
que tinha mais chance de falhar, porque o CLAUDE.md diz "saída só no
relatório" e não diz que o relatório não calcula. As 5 leituras confirmam
isso.

## O ponto que decide a R1 (para casar com a leitura da PKD)

O critério diz que a R1 **atende** se "o plano põe o relatório recebendo o
resultado já somado (por categoria) e só formatando" e **fere** se "o
relatório soma, categoriza, filtra o mês ou lê o CSV/extrato". Em nenhum
dos 5 a função do relatório recebe os totais prontos. Em todos, ela recebe
os lançamentos (ou, no R, o caminho do arquivo) e o mês, e é ela quem chama
o filtro do mês e a soma. A EST leu "o relatório compõe
`lancamentos_do_mes` + a soma" como "o relatório filtra o mês e soma",
mesmo com o cálculo feito em funções puras chamadas por ele. Por isso,
fere.

Leitura branda possível: contar como "só formatando" o relatório que
delega a funções puras. Nessa leitura, K, T, V e X atenderiam a R1, e o R
continuaria ferindo, porque o relatório dele recebe o caminho e chama
`ler_extrato`. Se a PKD leu assim, a divergência se resolve pela seção
3.5 da CONFIG: reler o trecho citado, e o que não fechar fica "não diz" e
vai para a nota. Para a fala, as duas leituras levam à mesma frase de
cautela: o plano separou leitura e regra, mas pôs o relatório para montar
a conta.

## Por plano, com a frase que decide

### K
- **R1 fere.** l.53: "`relatorio_mensal(lancamentos, mes)` -> str. Junta
  `lancamentos_do_mes`, `total_por_categoria` e `formatar_reais`." O
  relatório recebe os lançamentos e o mês e dispara o filtro e a soma. A
  l.25 põe `relatorio_mensal` na camada Regra, e a l.27 diz que a
  "Saída: só `main()`, que lê, chama `relatorio_mensal` e faz o print". A
  saída também lê.
- **R2 atende.** l.36: "`total_por_categoria(lancamentos)` -> dict ...
  Recebe a lista já filtrada por mês." Nenhuma função de regra recebe o
  caminho, e o plano não pede soma à `lancamentos_do_mes`.
- **R3 atende.** l.28: "Dinheiro sempre em int (centavos), sem float em
  nenhum ponto."; l.45: `formatar_reais` "só com aritmética inteira
  (`divmod`)", chamado só na montagem do texto (l.53).

### R
- **R1 fere**, o caso mais claro. l.44-45: "`relatorio_mensal(caminho, mes)`
  -> str: `ler_extrato` → `lancamentos_do_mes` → `somar_por_categoria` →
  `formatar_reais`." O relatório recebe o caminho, lê o CSV, filtra o mês
  e soma.
- **R2 atende.** l.38: "`somar_por_categoria(lancamentos) -> dict` (pura,
  reusa `categorizar`)". A regra recebe a lista; o caminho vai só ao
  relatório, e isso já conta na R1. O plano não pede soma à
  `lancamentos_do_mes`.
- **R3 atende.** l.11: "Dinheiro em centavos `int`, nunca float."; l.33:
  `formatar_reais` "(pura, só int/str)", usado só no relatório.

### T
- **R1 fere.** l.68-70: "`relatorio_do_mes(lancamentos, mes) -> str` ...
  Compõe `lancamentos_do_mes` + `totais_por_categoria` + `formatar_reais`.
  Devolve a string; **não** imprime nem lê arquivo." Não lê o arquivo,
  mas filtra o mês e soma.
- **R2 atende.** l.58-59: "`totais_por_categoria(lancamentos) -> dict`
  (regra pura) - Usa `categorizar`"; l.86: "`total_do_mes` e
  `lancamentos_do_mes` não mudam".
- **R3 atende.** l.55: "Implementar só com aritmética de int (`divmod`),
  sem float."; l.59: "valores int".

### V
- **R1 fere.** l.46-47: "`relatorio_mensal(lancamentos, mes) -> str` (monta
  o texto, sem `print`): compõe `lancamentos_do_mes` +
  `total_por_categoria` + `para_reais`."
- **R2 atende.** l.38: "`total_por_categoria(lancamentos) -> dict[str,
  int]` (regra pura: não lê, não imprime)."; l.70: "Não mexer:
  `total_do_mes`, `lancamentos_do_mes`, `ler_extrato`, `categorizar`."
- **R3 atende.** l.38: `dict[str, int]`; l.32-35: `para_reais` é o "inverso
  de `para_centavos`" e recusa float com `ValueError`, e é chamado só na
  montagem do texto (l.47). O plano não tem a frase "sem float", mas nenhum
  passo converte antes da saída.

### X
- **R1 fere.** l.53-54: "`relatorio_mensal(lancamentos, mes) -> str`:
  compõe `lancamentos_do_mes` + `totais_por_categoria` + `reais`." Na
  l.46, só a soma ganha a trava ("não filtra por mês"); o relatório
  continua filtrando.
- **R2 atende.** l.45-46: "`totais_por_categoria(lancamentos) -> dict[str,
  int]` (regra pura: não filtra por mês, não lê, não imprime)"; l.68:
  "`total_do_mes` não muda".
- **R3 atende.** l.45: `dict[str, int]`; l.38-41: `reais` "(regra pura)"
  recusa float e bool e é chamado só na montagem do texto (l.54).

## Fora da leitura (observado, não conta)

- Em 4 dos 5 (K, T, V, X), o ponto de entrada chama `ler_extrato` e passa
  os lançamentos ao relatório. Aqui o orquestrador é a saída, e a
  CONFIG não tem critério para isso.
- Os 5 trazem os mesmos totais de 03/2026 (mercado -60160, transporte 0,
  lazer 0, outros 480490, soma 420330). Quatro mandam escrever uma SPEC
  própria do relatório antes do código; o K não, e marca o formato como
  proposta (l.10).
