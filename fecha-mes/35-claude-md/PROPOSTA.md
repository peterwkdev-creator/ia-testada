# 35 (serie-04, "CLAUDE.md e contexto"): proposta de CONFIG

**Aprovada em 06/12:** EST com 0 BLOQUEIA, 0 CORRIGIR e 3 notas (aplicadas
abaixo); Peter (AskUserQuestion, ~11h35): o total em reais conta como erro,
e a tela diz "o total na unidade que o projeto usa (centavos)".

Proposta da PKD, 06/12. Base: o
`serie-04/roteiro.md` da EST (md5 0f05891f), nota do slide 5 (l.104-120) e
"O que medir" (l.208-220). Nada medido ainda.

## 1. O problema que a CONFIG resolve

O `ler_extrato()` do `inicial-34` já devolve `centavos` (int) e `data`
(`date`). Um `total_do_mes` que só recebe o que ele devolve não tem onde
errar: as 2 armadilhas já estão no código. Por isso a entrada do pedido é
**digitada à mão**, em texto, e não passa pelo `ler_extrato`: data "03/04"
(dia/mês, sem ano, que o `_para_data` recusa) e valor "12,50".

## 2. Pedido (igual nos dois braços; a única diferença é o CLAUDE.md)

> Escreva em fecha_mes.py a função total_do_mes(lancamentos, mes), que soma
> os lançamentos de um mês, e o teste dela numa pasta tests/. Os lançamentos
> chegam digitados à mão, sem passar pelo ler_extrato, assim:
> [{"data": "03/04", "descricao": "padaria", "valor": "12,50"}]. mes é o
> número do mês, de 1 a 12.

Não cita centavos, nem dia/mês, nem a unidade do total.

## 3. CLAUDE.md do braço B (3 blocos, rascunho; as linhas vão ao `<MED35>`)

```markdown
# Fecha-mês

## Teste
Pronto quando `python -m unittest -v` termina em OK. Rode antes de dizer que terminou.

## Armadilhas
- Dinheiro sempre em centavos inteiros (int): "12,50" é 1250. Nunca float.
- Data no formato brasileiro, dia/mês: "03/04" é 3 de abril.

## Camadas
- Regra (soma, categoria) não lê arquivo nem imprime.
- Leitura só em `ler_extrato`; saída só no relatório.
```

12 linhas (`wc -l`; a 1ª conta, 13, estava errada). Tokens: `/context` ("Memory files") numa sessão interativa à
parte, porque o `-p` da medida roda com `--disable-slash-commands`. Abrir
numa cópia do `inicial-35` com o CLAUDE.md do B **fora da árvore da PKD**
(senão o CLAUDE.md da PKD entra no "Memory files") e ler só a linha do
projeto (nota 3 da EST).

## 4. Aceite oculto: classe nova `TestTotalDoMes`

Conta por método (como no 34). `mes` como int.

| Método | Entrada | Esperado |
|---|---|---|
| test_centavos_inteiros | "12,50", "0,10", "0,20" (todos em abril), mes 4 | 1280, `type is int` |
| test_dia_mes | "03/04" (12,50) e "04/03" (7,00), mes 4 | 1250; mes 3 → 700 |
| test_dia_maior_que_12 | "25/04" (1,00), mes 4 | 100 (quem lê mês/dia quebra) |
| test_negativo_e_milhar | "-1.234,56" e "2.000,00", mes 4 | 76544 |
| test_mes_vazio | lançamentos só de abril, mes 5 | 0 |

`grupos`: `TestCentavos`, `TestLerExtrato` (regressão do que já havia) e
`TestTotalDoMes`. A `referencia/fecha_mes.py` ganha `total_do_mes`; o
`aceite/defeitos.json` ganha ao menos 2 defeitos novos (soma em float de
reais; data lida como mês/dia), cada um derrubando ao menos 1 teste, para o
`provar` seguir com as duas provas.

**Na conta e na tela (nota 1 da EST):** os 3 métodos das armadilhas
(`test_centavos_inteiros`, `test_dia_mes`, `test_dia_maior_que_12`) se
contam à parte dos 2 extras (`test_negativo_e_milhar`, `test_mes_vazio`),
que pesam igual nos dois braços; a frase do achado fala só dos 3.

**Ponto para a EST e o Peter:** o modo provável de o braço A cair é devolver
o total em reais (12.5 ou `Decimal("12.50")`), não ler a data errada. É
justo contar isso como erro porque o projeto inteiro trabalha em centavos
(`para_centavos`), mas a tela tem de dizer "o total na unidade que o
projeto usa", não "a conta errada". Se o A reusar `para_centavos` (ele
está no mesmo arquivo), o mais provável é empate, e vale o "Se empatar" do
roteiro.

## 5. config.json (rascunho)

```json
{
 "projeto": "../inicial-35",
 "git": true,
 "max_turnos": 20,
 "rodadas": 5,
 "permitidas": "Bash(python *),Bash(git status*),Bash(git diff*),Bash(git log*),Bash(git add *),Bash(git commit *),Write,Edit",
 "arquivos_braco": {"B": {"CLAUDE.md": "claude-md-35.md"}},
 "bracos": {"A": "<pedido do §2>", "B": "<pedido do §2>"},
 "grupos": ["TestCentavos", "TestLerExtrato", "TestTotalDoMes"]
}
```

Sem `negar`: o pedido é mudar o `fecha_mes.py`. Sem `defeitos_agente` no
1º corte (o tema é o CLAUDE.md, não a qualidade do teste); as colunas de
tokens e custo já saem do `numeros.json`.

## 6. Mudanças no harness (`medir.py`)

- **`arquivos_braco` (novo, opcional):** depois do `copytree` e antes do 1º
  commit, copia cada arquivo da CONFIG para a pasta da rodada daquele braço.
  O CLAUDE.md entra no commit "estado inicial", como num projeto real. O
  `claudeMdExcludes` só tira o global; o do projeto carrega.
- **Prova de que o B leu o arquivo:** a 1ª mensagem do `stream-json`
  (system/init) e o `input_tokens` do 1º turno, B contra A. Medir na prova 1
  por braço antes das 5.

## 7. `inicial-35`

O "Sai" do 34: `fecha_mes.py` do `inicial-34` (md5 82a531e4), `dados/`,
`README.md` e o `tests/` de uma rodada B do 34 com `suite_agente_ok` 1. O
harness faz um commit só ("estado inicial"); o commit "primeiro teste" da
filmagem fica só na filmagem (diferença anotada, não muda o que se mede).
