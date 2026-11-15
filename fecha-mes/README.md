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
  commits, recusas e se citou a suíte oculta; nenhum texto da sessão).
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

Detalhe do CONFIG no começo do `medir.py`. Cada post diz o sha256 da suíte
que usou; mudar o `INTERFACE.md` é mudar a suíte no mesmo commit.
