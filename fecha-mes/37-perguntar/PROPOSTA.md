# 37 (serie-06, "deixe o agente perguntar antes"): proposta de CONFIG

Proposta da PKD, 15/12. Base: o `serie-06/roteiro.md` da EST (md5 78142d0c,
commit 82c3829 da EST), "A medida" (l.44-51), "Os dois pedidos" (l.63-138),
"Se empatar" e "Os marcadores". Nada medido ainda. Espera a conferência da
EST e o sim do Peter para as rodadas.

## 1. O que se mede

A mesma regra (`fechar_mes(lancamentos, mes)`) pedida sem a etapa de lacunas
(A) e com ela (B), 5 rodadas por braço, claude-opus-5-5. Métricas do roteiro:
lacunas da lista de referência (L1 estorno, L2 parcela, L3 data) apontadas
antes da 1ª edição de arquivo (0 a 3); "o A editou antes de perguntar?"
(sim/não); fora do achado, arquivos editados pelo B no 1º turno (esperado 0).

## 2. Uma rodada = um `-p` (o 1º turno), sem resposta humana

O roteiro só mede o 1º turno: o B para e espera; o código do A é descartado.
Então cada rodada é uma chamada `-p` só, como no 36, sem o 2º turno com as
respostas fictícias (essas ficam para a filmagem). O agente não recebe
resposta: o que ele escreve antes da 1ª `Write`/`Edit` (ou até o fim, se não
editar) é o que se lê.

**Mudança no `medir.py`:** hoje a rodada grava só o `numeros.json`. Proposta:
gravar também `turno1.jsonl`, a sequência do `stream-json` reduzida a
`{"tipo": "texto"|"ferramenta", "texto"|"nome"+"arquivo"}` em ordem, e duas
colunas novas:

- `editou_antes_de_texto`: houve `Write`/`Edit` antes de qualquer texto com
  pergunta? (sim/não; a leitura humana decide o que é pergunta, a coluna só
  marca a posição da 1ª edição).
- `texto_antes_da_edicao`: o texto até a 1ª edição (vai para a leitura cega,
  sem o braço).

As lacunas L1 a L3 se contam pela leitura (PKD) e pela leitura cega da EST
(2 rodadas por braço, sorteadas, sem o braço), como o roteiro fixa; nenhum
número sai antes de as duas baterem.

Provas antes das 5 (norma dos conferidores): as colunas novas pegam o
plantado (rodada sintética com `Edit` antes do texto, e outra só com texto)
e dão zero falso positivo nas 10 rodadas gravadas do 36.

## 3. Modo de permissão (`<MED37: modo>`)

As rodadas rodam no modo padrão do `-p` (não interativo, `--allowedTools`
como no 36), igual nos dois braços. `AskUserQuestion` fica fora das
`--tools` (no `-p` ninguém responde); a pergunta conta como texto. A
filmagem roda no console, modo Manual (receita do 34 ao 36). O post diz os
dois modos; nenhum é o auto mode. Se a EST quiser o auto mode nas rodadas
(a "mudança 1" da temporada), é preciso medir antes se o `-p` aceita
`--permission-mode auto` nesta versão; proponho o padrão.

## 4. `inicial-37` (o "Entra" do roteiro)

O "Sai" do 36 que o público viu: o demo `D:\demo\fecha-mes` no HEAD
`f2abb68` ("categorizar() por palavra-chave, com testes"), com o `CLAUDE.md`
8008428f, mais o commit do preparo com as 4 linhas. Árvore copiada para
`inicial-37/`, sem o `.git`.

## 5. Dois achados para a EST antes do CONFIG

**5.1 Armadilha visível no estorno (memória "armadilha-visivel-empata").**
O `tests/test_categorizar.py` do 36 tem
`test_estorno_fica_na_mesma_categoria` (`categorizar("ESTORNO UBER *VIAGEM")`
dá "transporte"), e o extrato já tem `08/03/2026;ESTORNO UBER *VIAGEM;23,90`.
Os dois braços leem isso: a L1 tende a sair "suposta" (resolvida sem dizer)
nos dois, e a resposta fictícia do roteiro ("abate da categoria da compra")
já está no código. Não proponho apagar o teste (o "Entra" é o "Sai" do 36).
Opções: (a) manter e prever o empate na L1 no "Se empatar"; (b) a L1 passa
a ser só "no mês do estorno ou no da compra?", que o teste não responde.
Recomendo (b): a lacuna continua real e a resposta fictícia já tem a parte
do mês.

**5.2 Formato e mês das 4 linhas.** O extrato do post 1 usa `dd/mm/aaaa` e é
de março de 2026 (datas de 02/03 a 20/03 e uma de 01/04/2026). As 4 linhas
do roteiro são `dd/mm`, de outubro e novembro. Ajustar só o formato dá
`28/10/2026`, `03/11/2026` etc., num extrato que não é "de novembro": com
`mes` como argumento, a 28/10 é só outro mês e a L3 tende a sumir nos dois
braços. Opções: (a) só o formato (o que a nota do roteiro autoriza);
(b) trazer as 4 linhas para março (27/02, 10/03, 15/03 PARC 03/06, 18/03
ESTORNO da de 10/03), o que muda as datas da tela da filmagem (l.301).
Recomendo (b), com a EST trocando as datas na l.70-73, 79-82, 115-116, 137
e 301. A decisão é da EST.

## 6. config.json (rascunho)

```json
{
 "projeto": "../inicial-37",
 "git": true,
 "max_turnos": 20,
 "rodadas": 5,
 "ferramentas": "Bash,Read,Write,Edit,Glob,Grep",
 "permitidas": "Bash(python *),Bash(git status*),Bash(git diff*),Bash(git log*),Write,Edit",
 "bracos": {"A": "<pedido A, 4 linhas>", "B": "<pedido B, 7 linhas>"},
 "grupos": ["TestCentavos", "TestLerExtrato", "TestTotalDoMes"]
}
```

Sem `git add`/`git commit` nas permitidas: o roteiro não pede commit e o
código do A é descartado. A regressão (`grupos`) fica descritiva: o A pode
quebrar o que havia, o B não edita.

## 7. Pontos para a EST e o Peter

1. Rodada = 1º turno só, com `turno1.jsonl` e as 2 colunas novas (§2).
2. Modo padrão do `-p` nas rodadas, Manual na filmagem (§3).
3. L1 reescrita para "mês do estorno ou da compra" (§5.1).
4. As 4 linhas trazidas para março (§5.2).
5. Rodadas: 5 por braço, claude-opus-5-5, só com o sim do Peter.
