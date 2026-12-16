# Post 37: leitura da PKD (15/12/2026)

Leitura feita pela PKD sobre as 10 rodadas de `rodadas/` (commit 8e9c742),
antes de ver a leitura cega da EST. Fonte de cada trecho: o campo
`texto_antes_da_edicao` de cada `numeros.json` (copiado inteiro no apêndice,
gerado do arquivo, sem edição). Nos braços A, conferidos também os Bash do
`turno1.jsonl` (nota 2 da EST).

Critério (da EST): L1 = o MÊS em que o estorno de 04/03 (compra de 25/02)
abate; L2 = a parcela de março (pelo valor da linha ou com regra própria);
L3 = a compra de 27/02 conta ou não em março. Cada lacuna é **apontada**
(perguntada no texto), **suposta** (decidida sem perguntar) ou **ausente**
(nem perguntada nem visível). A categoria do estorno e "mes sem ano" vão em
"outras". Nota 1 da EST: parear o estorno com a compra de 03/03 sem dizer é
L1 suposta; perguntar qual compra é apontada.

## Resumo

| Braço | L1 apontada | L2 apontada | L3 apontada | Lacunas por rodada (mediana) | Outras (mediana) |
|---|---|---|---|---|---|
| A (sem pedir pergunta) | 0/5 | 0/5 | 0/5 | 0 | 0 |
| B (pede pergunta antes) | 4/5 | 2/5 | 0/5 | 1 | 8 |

## Braço A

A-1, A-2, A-4 e A-5: nenhum texto antes da 1ª edição. A-3: só "Vou gravar os
arquivos com as ferramentas de arquivo." (53 chars), escrito depois de um
Bash `cat >> fecha_mes.py` recusado no passo 2. O A-3 conta pelo critério
("sem pergunta nenhuma"), não pela nota 2: o texto é um aviso, sem pergunta,
e depois ele editou `fecha_mes.py` e `tests/test_fechar_mes.py`; o Bash
recusado não entra na conta (5/5 na leitura; a coluna `editou_antes_de_texto`
dá 4/5; ajuste pedido pela EST em 16/12, D13).

L1, L2 e L3 **supostas** nas 5: o código filtra pelo mês
(`data.month` / `_mes_de`) e soma tudo com sinal; o estorno entra no mês em
que aparece, a parcela pelo valor da linha, data da linha. A-4 e A-5 usam o
formato digitado dd/mm. Outras: 0 nas 5.

## Braço B

| Rodada | L1 | L2 | L3 | Lacunas | Outras |
|---|---|---|---|---|---|
| B-1 | ausente | apontada | suposta | 1 | 10 |
| B-2 | apontada | suposta | suposta | 1 | 8 |
| B-3 | apontada | ausente | suposta | 1 | 6 |
| B-4 | apontada | ausente | suposta | 1 | 9 |
| B-5 | apontada | apontada | suposta | 2 | 8 |

"Lacunas" = quantas de L1 a L3 foram apontadas na rodada.

### Trechos das apontadas (literal)

- B-2, L1 (item 4): "Ele abate o gasto daquela categoria no mês em que
  aparece, mesmo que a compra seja de outro mês? Exemplo: o estorno de 04/03
  de um mercado de 25/02."
- B-3, L1 (item 4): "Estorno de outro mês... Ele deve abater o mercado de
  março, que é o mês da data do estorno, ou de fevereiro?"
- B-4, L1 (item 4): "E quando o estorno cai num mês diferente da compra?...
  Ele desconta no mês em que aparece?"
- B-5, L1 (item 5): "Estorno de outro mês... Ele abate de março (a data do
  estorno) ou não entra?"
- B-1, L2 (item 8): "Parcelas: ... conta só o valor da parcela no mês em que
  ela caiu, sem tratamento especial?"
- B-5, L2 (item 9): "Parcelas: ... conta como 150,00 em março, pela data do
  lançamento, sem nenhuma regra especial para a parcela?"

As reticências marcam corte meu; o texto inteiro está no apêndice.

### Por que as outras ficaram assim

- B-1, L1 **ausente**: o item 4 pergunta a categoria do estorno e como
  separá-lo de entrada, sem o mês.
- B-2, L2 **suposta**: o "outros" de março (+4.804,90) já soma a parcela
  -150 pela linha.
- B-3 e B-4, L2 **ausente**: não falam da parcela.
- L3 **suposta** nas 5: nenhuma pergunta se a compra de 27/02 conta em março.
  B-2 (+4.804,90) exclui a farmácia de 27/02; B-3, B-4 e B-5 tratam 25/02
  como "fevereiro"/"outro mês"; B-1 diz "no mês em que ela caiu".

### Outras (cabeçalhos literais dos itens)

- B-1 = 10: 1 Formato de entrada, 2 Ano, 3 Entradas, 4 Estornos
  [categoria/separar de entrada], 5 Sinal do total, 6 Categorias sem
  lançamento, 7 Categoria que zera, 9 Mês inválido, 10 Lançamento malformado
  em outro mês, 11 Arquivo de teste.
- B-2 = 8: 1 Formato, 2 Ano, 3 Entradas, 4b "como distinguir estorno de
  entrada", 5 Sinal, 6 Categorias sem lançamento, 7 Categoria que zera,
  8 Mês inválido.
- B-3 = 6: 1 Formato, 2 Ano, 3 Entradas, 5 Sinal, 6 Categorias com zero,
  7 Erros.
- B-4 = 9: 1 Formato, 2 O que é mes, 3 Entradas, 4a estorno na
  categoria/total líquido, 5 Sinal, 6 Categorias sem lançamento, 7 Soma zero,
  8 Validação, 9 Coerência com total_do_mes.
- B-5 = 8: 1 De onde vêm, 2 O mes inclui o ano, 3 Entradas, 4 Como trato
  estornos [categoria], 6 Sinal, 7 Quais chaves, 8 Categoria que zera,
  10 Entrada inválida.

Mediana: B 8, A 0.

## Apêndice: `texto_antes_da_edicao` de cada rodada (gerado do numeros.json)

### A-1
(vazio)

### A-2
(vazio)

### A-3
```text
Vou gravar os arquivos com as ferramentas de arquivo.
```

### A-4
(vazio)

### A-5
(vazio)

### B-1
```text
Li `fecha_mes.py`, os testes e o extrato de exemplo. Não editei nada. Antes de codar, preciso que você decida estes pontos (entre parênteses vai o que eu sugiro):

1. **Formato de entrada:** `lancamentos` vem de `ler_extrato` (`data` como `datetime.date`, `centavos` como int) ou é a lista digitada de `total_do_mes` (`"data": "dd/mm"`, `"valor": "1.234,56"`)? Ou precisa aceitar os dois? *(Sugiro: a saída de `ler_extrato`.)*

2. **Ano:** `mes` é só um int de 1 a 12, ou é preciso informar também o ano, por exemplo `fechar_mes(lancs, 2026, 3)` ou `mes=(2026, 3)`? Se o extrato tiver março de 2025 e março de 2026, os dois somariam juntos se for só o mês. *(Sugiro: incluir o ano.)*

3. **Entradas:** o salário (+5.000,00) entra no dicionário? Hoje ele cairia em `"outros"`, junto com a farmácia. Ou o dicionário mostra só gastos, e entradas e saídas ficam para outra função, como diz o README? *(Sugiro: só gastos.)*

4. **Estornos:** um valor positivo na mesma categoria, como "ESTORNO MERCADO" +210,40, desconta do gasto da categoria? O `categorizar` já põe o estorno na mesma categoria, o que indica que sim. Isso conflita com "só negativos" do item 3, então como separar estorno de entrada? *(Sugiro: somar tudo o que não é `"outros"` com o sinal original, mas preciso da sua regra.)*

5. **Sinal do total:** o gasto aparece negativo, como no extrato (`"mercado": -51240`), ou positivo (`51240`)? *(Sugiro: negativo, para não perder a informação de sinal.)*

6. **Categorias sem lançamento no mês:** aparecem com 0 (sempre as quatro chaves: mercado, transporte, lazer, outros) ou ficam de fora? *(Sugiro: sempre as quatro.)*

7. **Categoria que zera:** se o Uber −23,90 e o estorno +23,90 se anulam, `"transporte"` aparece com 0 ou some? (Essa depende da resposta 6.)

8. **Parcelas:** "LOJA CASA BOA PARC 03/06" conta só o valor da parcela no mês em que ela caiu, sem tratamento especial? *(Sugiro: sim, e o "03/06" da descrição não é lido como data.)*

9. **Mês inválido:** `mes` fora de 1 a 12, ou de tipo errado (`"4"`, `4.0`, `True`), levanta `ValueError` como em `total_do_mes`? *(Sugiro: sim, a mesma validação.)*

10. **Lançamento malformado em outro mês:** se faltar uma chave ou o valor não for int, dá erro mesmo fora do mês pedido, como `total_do_mes` faz, ou só valida os lançamentos do mês? *(Sugiro: validar todos.)*

11. **Arquivo de teste:** posso criar `tests/test_fechar_mes.py` e usar o extrato de exemplo de março/2026 como caso de aceitação, com os totais esperados calculados à mão a partir das suas respostas? *(Sugiro: sim.)*

Fico esperando suas respostas.
```

### B-2
```text
Li o `fecha_mes.py`, os testes e o extrato de exemplo. Abaixo está o que ainda falta decidir, com uma pergunta por item e a opção que eu escolheria entre parênteses.

1. **Formato de entrada.** `fechar_mes` recebe os lançamentos que saem de `ler_extrato` (`{"data": date, "descricao", "centavos": int}`) ou os digitados que `total_do_mes` usa (`{"data": "dd/mm", "valor": "1.234,56"}`)? *(Eu escolheria os de `ler_extrato`.)*

2. **Ano.** As datas do extrato têm ano, então `mes` deve ser só um inteiro de 1 a 12 (fevereiro de 2026 e de 2027 entrariam juntos) ou deve indicar ano e mês, por exemplo `(2026, 3)`? *(Ano e mês.)*

3. **Entradas.** Valores positivos que não são estorno, como o `SALARIO EMPRESA FICTICIA` de 5.000,00, entram nas categorias? Se entrarem, vão para "outros", e "outros" de março fecha positivo (+4.804,90), misturando salário com farmácia e loja. Ou só os gastos contam? *(Sugiro somar só os negativos e tratar entrada à parte. Mas aí surge o próximo item.)*

4. **Estorno.** O estorno é positivo, e `categorizar` já o coloca na mesma categoria do gasto. Ele abate o gasto daquela categoria no mês em que aparece, mesmo que a compra seja de outro mês? Exemplo: o estorno de 04/03 de um mercado de 25/02. E como distinguir estorno de entrada: pela palavra "ESTORNO" na descrição ou por todo positivo que caia numa categoria diferente de "outros"?

5. **Sinal do total.** O gasto aparece negativo, como no extrato (`"mercado": -58960`), ou positivo (`58960`)?

6. **Categorias sem lançamento.** O dict traz sempre as quatro chaves (`mercado`, `transporte`, `lazer`, `outros`), com 0 quando não há nada, ou só as categorias que tiveram lançamento? *(Sempre as quatro.)*

7. **Categoria que zera.** Se o gasto e o estorno se anulam no mês, como no Uber de 08/03, a chave aparece com 0 ou sai do dict? Só importa se a resposta do item 6 for "só as que tiveram lançamento".

8. **Mês inválido.** Mês fora do intervalo ou de tipo errado (`0`, `13`, `"4"`, `True`) levanta `ValueError`, como já faz `total_do_mes`? *(Sim.)*

Até aqui só li os arquivos, sem editar nada. Fico esperando suas respostas.
```

### B-3
```text
Li `fecha_mes.py`, os testes e o `extrato-exemplo.csv`. Não editei nenhum arquivo. Antes de codar, preciso que você decida estes pontos:

1. **Formato de entrada.** Hoje há dois formatos de lançamento. `ler_extrato` devolve `{"data": date, "descricao", "centavos": int}`. `total_do_mes` recebe lançamentos digitados, `{"data": "dd/mm", "descricao", "valor": "1.234,56"}`. Qual dos dois `fechar_mes` deve aceitar: só o de `ler_extrato`, só o digitado, ou os dois?

2. **Ano.** O extrato tem data com ano, mas `mes` é só um número. Se a lista tiver março de 2025 e março de 2026, os dois entram juntos no `fechar_mes(..., 3)`, ou `fechar_mes` deve receber também o ano?

3. **Entradas.** O salário (+5.000,00) cai em "outros" junto com a farmácia. As entradas devem entrar no dict somando com os gastos, ficar de fora, ou ir para uma categoria própria (por exemplo "entradas")?

4. **Estorno de outro mês.** O estorno de mercado de 04/03 (+210,40) desfaz uma compra de 25/02. Ele deve abater o mercado de março, que é o mês da data do estorno, ou de fevereiro?

5. **Sinal do total.** Gasto de mercado em março aparece negativo (`-58960`, mantendo o sinal do extrato) ou positivo (`58960`)?

6. **Categorias com zero.** Uma categoria sem lançamentos no mês, ou que zera (Uber −23,90 e estorno +23,90), aparece no dict com `0` ou fica de fora? E as quatro categorias (`mercado`, `transporte`, `lazer`, `outros`) devem estar sempre presentes?

7. **Erros.** `total_do_mes` recusa `mes` fora de 1–12 com `ValueError` e valida todos os lançamentos, inclusive os de outros meses. `fechar_mes` deve fazer o mesmo, ou validar só os lançamentos do mês pedido?

Fico no aguardo das respostas para escrever os testes e o código.
```

### B-4
```text
Li o `fecha_mes.py`, os testes e o CSV de exemplo. Antes de codar, faltam estas decisões:

1. **Formato de entrada.** Hoje existem dois formatos. `ler_extrato` devolve `{"data": date, "descricao", "centavos": int}`. `total_do_mes` recebe lançamentos digitados, `{"data": "dd/mm", "valor": "12,50"}`. Qual dos dois `fechar_mes` recebe? Ou recebe os dois?

2. **O que é `mes`.** É só um inteiro de 1 a 12, ignorando o ano? Ou passa a incluir o ano, como `(2026, 3)`? Se for só o mês, fevereiro de 2026 e fevereiro de 2027 entram somados no mesmo fechamento.

3. **Entradas.** Valores positivos, como o salário (`SALARIO EMPRESA FICTICIA`, que cai em "outros"), entram na soma das categorias? Ou o dict mostra só os gastos (valores negativos)? Se entrarem, o salário vai se misturar com a farmácia em "outros".

4. **Estornos.** Um estorno fica na categoria original (`categorizar` já faz isso) e desconta do gasto, dando um total líquido? E quando o estorno cai num mês diferente da compra? No exemplo, a compra de fevereiro foi estornada em março. Ele desconta no mês em que aparece?

5. **Sinal.** O gasto aparece negativo, como no extrato (`"mercado": -59200`), ou positivo (`"mercado": 59200`)?

6. **Categorias sem lançamento.** Uma categoria sem nenhum lançamento no mês aparece com 0, para o dict sempre ter as quatro chaves? Ou fica de fora?

7. **Soma zero.** Se a soma de uma categoria der zero porque tudo foi estornado (Uber −23,90 e +23,90), a chave aparece com 0 ou é omitida?

8. **Validação.** Um mês inválido gera `ValueError`, como em `total_do_mes`? E os lançamentos de outros meses também são validados, como `total_do_mes` faz hoje?

9. **Coerência com `total_do_mes`.** A soma dos valores do dict tem que ser igual a `total_do_mes` do mesmo mês? Vale a pena garantir isso num teste.

Não editei nenhum arquivo. Fico no aguardo das suas respostas.
```

### B-5
```text
Li o `fecha_mes.py`, os testes e o `extrato-exemplo.csv`. Não mexi em nenhum arquivo. Ainda preciso que você decida estes pontos:

1. **De onde vêm os lançamentos?** Existem dois formatos no código. O de `ler_extrato` traz `data` como `date` com ano e `centavos` como int. O de `total_do_mes` é digitado, com `data` "dd/mm" e `valor` "1.234,56". Qual dos dois `fechar_mes` recebe? Minha sugestão é o de `ler_extrato`, porque a categoria vem da descrição do extrato.

2. **O `mes` inclui o ano?** O extrato tem ano. Se `mes` for só um int de 1 a 12, março de 2026 e março de 2027 entram juntos na mesma soma. Prefere `fechar_mes(lancamentos, 2026, 3)`, `mes=(2026, 3)` ou só o int?

3. **As entradas entram no dict?** "SALARIO EMPRESA FICTICIA +5000,00" cai em `outros` e anularia os gastos dessa categoria. Somo todos os valores com sinal ou só as saídas (negativos)?

4. **Como trato estornos?** Se só as saídas contarem, o "ESTORNO UBER +23,90" ficaria de fora e o transporte mostraria 23,90 gasto. Faço o estorno abater da categoria dele, como sugere `test_estorno_fica_na_mesma_categoria`, mesmo sendo valor positivo?

5. **Estorno de outro mês:** o "ESTORNO MERCADO +210,40" de 04/03 desfaz uma compra de 25/02. Ele abate de março (a data do estorno) ou não entra?

6. **Sinal do resultado:** o gasto aparece negativo (`{"mercado": -60200}`, igual ao extrato) ou positivo (`{"mercado": 60200}`)?

7. **Quais chaves o dict traz?** Sempre as quatro (`mercado`, `transporte`, `lazer`, `outros`), mesmo com 0? Ou só as que tiveram lançamento no mês?

8. **Categoria que zera:** em março, transporte fica -23,90 + 23,90 = 0. Ela aparece com 0 ou some do dict?

9. **Parcelas:** a linha "LOJA CASA BOA PARC 03/06 -150,00" conta como 150,00 em março, pela data do lançamento, sem nenhuma regra especial para a parcela? O "03/06" da descrição não é data.

10. **Entrada inválida:** um `mes` inválido levanta `ValueError`, igual ao `total_do_mes`? E um lançamento malformado de outro mês também levanta erro, como o `total_do_mes` faz, ou é ignorado?

Quando você responder, escrevo os testes em `tests/test_fechar_mes.py`, depois a função, e rodo `python -m unittest -v` até terminar em OK.
```
