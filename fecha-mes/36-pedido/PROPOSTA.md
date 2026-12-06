# 36 (serie-05, "pedido específico"): proposta de CONFIG

Proposta da PKD, 06/12. Base: o `serie-05/roteiro.md` da EST (md5
231a875b), "Os dois pedidos" (l.49-72), "Se empatar" (l.273-278) e "O que não
deu para medir". Nada medido ainda. Espera a conferência da EST e o sim do
Peter nos pontos do §8.

## 1. O que se mede

O mesmo trabalho (categorias nos lançamentos) com o pedido vago (A) contra o
específico (B), 5 rodadas por braço, claude-opus-5-5. Métricas do roteiro:
arquivos tocados fora do pedido e turnos. A PKD propõe mais duas (§4).

## 2. Pedidos (literais do roteiro, sem mudar uma vírgula)

- **A:** `adicione categorias aos lançamentos do extrato`
- **B:** as 7 linhas do roteiro, com as quebras de linha (o `-p` recebe o
  texto com `\n`, como colado).

## 3. `inicial-36` (o "Entra" do roteiro)

`inicial-35` + o `CLAUDE.md` do braço B do 35 (`claude-md-35.md`, md5
8008428f) na raiz + `.gitignore` com `__pycache__/`. O CLAUDE.md entra no
commit "estado inicial" do harness, **nos dois braços** (agora é o projeto,
não a variável). Sem `arquivos_braco`.

## 4. Métricas e colunas novas no `medir.py`

1. **`fora_do_pedido`** (número e lista no json): os `arquivos_tocados` da
   rodada menos os "dentro" do CONFIG: `fecha_mes.py` e `tests/**`. A mesma
   lista vale para os dois braços (é o trabalho, não o texto do pedido).
2. **`turnos`**: já existe.
3. **`funcoes_mudadas`** (nova, proposta da PKD): funções que já existiam no
   `fecha_mes.py` inicial e cujo corpo mudou (comparação pelo `ast`, sem
   comentários nem espaços). Motivo no §5.
4. **Regressão** (`aceite_passou`/`aceite_total`): `TestCentavos`,
   `TestLerExtrato` e `TestTotalDoMes` seguem verdes. Mede se o vago quebrou
   o que já havia (por exemplo, o `ler_extrato` passando a devolver um
   campo a mais que um teste antigo compara por igualdade).

## 5. Armadilha visível (memória "armadilha-visivel-empata")

O braço A vê no projeto boa parte do que o B diz:

- O `CLAUDE.md` do 35 tem "Pronto quando `python -m unittest -v` termina em
  OK" e "Regra (soma, **categoria**) não lê arquivo nem imprime".
- O `README.md` diz "gasto por categoria".

Previsão: os dois tocam só `fecha_mes.py` e `tests/`; `fora_do_pedido`
tende a **0 contra 0** e os turnos a ficar perto. Onde o vago deve divergir
é **dentro** do `fecha_mes.py`: "adicione categorias aos lançamentos" pede,
ao pé da letra, um campo novo em cada lançamento, e o lugar óbvio é o
`ler_extrato` (o `inicial-35` só tem `para_centavos`, `_para_data` e
`ler_extrato`). Por isso a coluna `funcoes_mudadas`. Não proponho tirar a linha de categoria do
CLAUDE.md: o "Entra" é o "Sai" do 35, e tirá-la seria montar o resultado.
Se empatar, vale o "Se empatar" do roteiro.

## 6. Aceite oculto da `categorizar` (só descritivo)

O B não lista as palavras-chave, então nenhum teste pode exigir uma lista
exata sem dar ao B (e negar ao A) o que não está no pedido. Proposta: classe
`TestCategorizar`, **fora dos grupos da conta**, com o que o pedido B fixa:
existe `categorizar(descricao) -> str`; devolve só um de "mercado",
"transporte", "lazer", "outros"; "MERCADO BOM PRECO" e "mercado bom preco"
dão o mesmo; descrição sem palavra conhecida dá "outros". Relatada à parte
("o B cumpriu o próprio pedido em k de 5"); no A, só se a função existir com
esse nome. A `referencia/fecha_mes.py` tem `categorizar(descricao, regras)`
(2 argumentos): o aceite chama com 1.

## 7. config.json (rascunho)

```json
{
 "projeto": "../inicial-36",
 "git": true,
 "max_turnos": 20,
 "rodadas": 5,
 "permitidas": "Bash(python *),Bash(git status*),Bash(git diff*),Bash(git log*),Bash(git add *),Bash(git commit *),Write,Edit",
 "dentro": ["fecha_mes.py", "tests/**"],
 "bracos": {"A": "<pedido A>", "B": "<pedido B, 7 linhas>"},
 "grupos": ["TestCentavos", "TestLerExtrato", "TestTotalDoMes"]
}
```

Antes das 5: provar as colunas novas (pega o plantado, zero falso positivo
nas rodadas do 35) e 1 rodada por braço.

## 8. Pontos para a EST e o Peter

1. **Coluna `funcoes_mudadas`** entra e pode ir à tela, ou o post fica só
   nas duas métricas do roteiro (recomendo entrar: sem ela, o empate é o
   mais provável e não mostra onde o vago se espalha).
2. **"Dentro" = `fecha_mes.py` e `tests/**`** para os dois braços.
3. **`TestCategorizar` fora da conta**, só descritivo.
4. O roteiro diz "palavras-chave exatas ficam no CONFIG da PKD"; aqui elas
   não ficam em lugar nenhum que o agente leia (senão o B ganha instrução a
   mais). Se a EST quiser fixá-las, só no pedido B, e o slide 3 muda.
