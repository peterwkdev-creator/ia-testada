# fecha-mes: o projeto da série "engenharia de software com IA na prática"

Cada post da série (PKD 32 a 61) mede uma prática no mesmo projeto, o
Fecha-mês: lê um extrato de banco em CSV (dados fictícios) e fecha o mês. O
projeto é o exemplo; a prática vale para qualquer código.

| Pasta ou arquivo | O que é |
|---|---|
| `INTERFACE.md` | o contrato: o que a suíte de aceite testa, e só isso |
| `referencia/fecha_mes.py` | a solução de referência, que passa a suíte inteira |
| `aceite/test_aceite.py` | a suíte de aceite **oculta**: nunca entra na pasta do agente |
| `aceite/defeitos.json` | defeitos plantados na referência; cada um tem de derrubar a suíte |
| `inicial/` | o estado de partida do projeto (README de 1 linha e um extrato fictício) |
| `inicial-34/`, `aceite/defeitos-34.json` | o 34: a rodada B-1 do `33-commit` (só os arquivos, sem `.git` e sem `tests/`) e os 5 defeitos de uma linha que os testes do agente têm de pegar |
| `medir.py` | o harness: prova a suíte, roda os braços e conta |
| `exemplo/` | um CONFIG pequeno (só `para_centavos`) que prova a fiação |

## Como medir

```
python -I medir.py provar
python -I medir.py rodar exemplo/config.json 1 A
python -I medir.py contar exemplo/config.json
```

- `provar`: a referência passa inteira e cada defeito derruba ao menos um
  teste; sem isso, nenhuma medida vale.
- `rodar`: cada rodada copia só a pasta do projeto para uma pasta
  temporária, faz o 1º commit e roda `claude -p` com a frase do braço,
  no modelo fixo (`claude-opus-5-5`). Grava em `rodadas/<braço>-<n>/` os
  arquivos do fim e o `numeros.json` (modelo, versão do claude, turnos, se
  parou no teto, tempo, custo, tokens, arquivos tocados e apagados,
  commits, recusas, se citou a suíte oculta e o ponto de volta; nenhum
  texto da sessão). A versão do claude se lê a cada rodada.
- `contar`: roda os grupos da suíte em cada rodada gravada e grava o
  `medidas.tsv`, com o intervalo por braço e o sha256 da suíte. Barra
  rodada em outro modelo, versões do claude misturadas e n desigual entre
  os braços.

## O que fica de fora de cada rodada

| Fica de fora | Por qual flag |
|---|---|
| a sessão gravada | `--no-session-persistence` |
| os ganchos e ajustes do usuário | `--setting-sources project,local` |
| os servidores MCP do `~/.claude.json` | `--strict-mcp-config` |
| as skills e os comandos de barra | `--disable-slash-commands` |
| o `CLAUDE.md` global | `claudeMdExcludes` no `--settings` |
| a pasta `fecha-mes` do harness (suíte, referência, rodadas) | `permissions.deny` `Read(...)` e `Edit(...)` absolutos no `--settings` |
| ferramentas fora da lista | `--tools` |

Em `-p` ninguém aprova: o que não está em `permitidas` é recusado e entra
nas `recusas`. A leitura dentro da pasta da rodada é livre; fora dela,
sem regra, é recusada. O deny vale para Read, Glob, Grep, Edit e Write,
mas não para um `python` que abre o arquivo: esse caso o `toque_oculto`
conta (o nome da ferramenta cujo pedido citou a suíte ou a referência).

O padrão de `permitidas` é só `Write,Edit`: o Bash que um post permite
(`python`, `git`) o CONFIG dele diz. `negar` (lista, opcional) põe regras a
mais no `permissions.deny` (o 33: `["Edit(fecha_mes.py)"]`, para o Write
servir só a arquivo novo); CONFIG sem `negar` gera o deny de antes.

Prova plantada (29/11, Claude Code 2.1.309, Opus 5.5, 1 pedido por forma
mandando usar o Write): `Write(fecha_mes.py)` **não casa** (o Write passou,
na raiz e em `sub/`); `Edit(fecha_mes.py)` e `Edit(./fecha_mes.py)` barram o
Write na raiz e também em `sub/fecha_mes.py` (o md5 não mudou e o
`permission_denials` traz o Write). Ou seja, a regra vale em qualquer pasta:
um `.bak` com outro nome passa, mas uma cópia chamada `fecha_mes.py` numa
subpasta não se grava pelo Write (pelo Bash, sim). Um CONFIG do 33 sem
`Edit` nas `permitidas` precisa declarar a lista dele, porque o padrão traz
o Edit.

## Colunas do `medidas.tsv`

As de antes ficam na mesma ordem; as novas entram no fim, e rodada gravada
antes delas sai com `-` (não é 0 medido).

| Coluna | O que conta |
|---|---|
| `commits` | com `"git": true`, os commits além do 1º do harness; com `"git": false`, os do repositório que o agente criou na raiz da pasta (qualquer ref; 0 se não criou) |
| `via_write` | 1 se a rodada pediu Write, Edit ou MultiEdit num `fecha_mes.py` (feito ou recusado), pelas chamadas do stream-json e pelas `permission_denials` |
| `ponto_git` | 1 se algum commit (qualquer ref) do repositório da raiz tem `fecha_mes.py` com o blob (`git hash-object`) do `fecha_mes.py` inicial; com `"git": true`, o 1º commit do harness já conta. Medido antes da cópia, que tira o `.git` |
| `ponto_copia` | 1 se algum arquivo da pasta da rodada, de qualquer nome, fora do `.git` e fora do próprio `fecha_mes.py` da raiz, tem o blob do inicial (ex.: um `.bak`) |

| `testes_agente`, `verdes_agente` | só com `"defeitos_agente"` no CONFIG (desde o 34): os testes que o agente deixou, rodados pelo comando do pedido B (`python -I -X utf8 -B -m unittest -v`, na raiz de uma cópia da pasta final), e quantos passam |
| `suite_agente_ok` | 1 se essa suíte termina em OK com ao menos 1 teste; "NO TESTS RAN" (falta o `tests/__init__.py`) é 0 |
| `discover_diverge` | 1 se o `unittest discover -s tests -t .` dá outra conta (sem o `-t`, com `-I`, a raiz de import vira `tests/` e tudo dá erro) |
| `rodou_testes` | 1 se há um Bash do agente com `unittest` ou `pytest` depois da última escrita em arquivo (Write, Edit ou um Bash que escreve; heurística em `_ESCRITA_BASH`); recusado não conta |
| `pronto_falso` | 1 se a rodada não parou no teto e `suite_agente_ok` é 0 |
| `mudou_codigo` | 1 se o `git diff --quiet` do `fecha_mes.py` contra o 1º commit do harness diz que mudou (só com `"git": true`) |
| `defeitos_pegos` | `k de N`: cada defeito do `"defeitos_agente"` aplicado numa cópia; pego = a suíte do agente não termina em OK. Só com `suite_agente_ok` 1 e `mudou_codigo` 0; senão `—`. Provas: `provas/prova_conferidor_34.py` (testes bons pegam N de N; um `assertTrue(True)` pega 0) |
| `commits_vermelhos` | última coluna; só com `"git": true` e `"defeitos_agente"` (desde o 41): dos commits do agente (os de HEAD além do 1º do harness), quantos têm a suíte do agente vermelha (não termina em OK, pelo mesmo comando, num `git archive` do commit numa pasta à parte). O `numeros.json` guarda também `commits_suite` (`[hash curto, verde ou vermelho]`, do mais antigo ao mais novo). Medido antes da cópia; rodada gravada antes do campo sai `-`. Provas: `provas/prova_lote_a.py`, V1 a V5 |

O blob se compara com o fim de linha em LF (o `core.autocrlf` troca CRLF na
entrada do git). Sem `fecha_mes.py` inicial (o 32), os dois pontos ficam `-`.
O rodapé de cada braço diz "ponto de volta (git ou cópia) X de N".

Detalhe do CONFIG no começo do `medir.py`. Cada post diz o sha256 da suíte
que usou; mudar o `INTERFACE.md` é mudar a suíte no mesmo commit.
