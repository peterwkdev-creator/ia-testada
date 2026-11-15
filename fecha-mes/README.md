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
  isolado (sem a sessão gravada, sem os ganchos e sem o CLAUDE.md global).
  Grava em `rodadas/<braço>-<n>/` os arquivos do fim e o `numeros.json`
  (modelo, turnos, tempo, custo, tokens, arquivos tocados, commits).
- `contar`: roda os grupos da suíte em cada rodada gravada e grava o
  `medidas.tsv`, com o intervalo por braço e o sha256 da suíte.

Detalhe do CONFIG no começo do `medir.py`. Cada post diz o sha256 da suíte
que usou; mudar o `INTERFACE.md` é mudar a suíte no mesmo commit.
