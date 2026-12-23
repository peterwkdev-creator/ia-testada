Li a SPEC.md, as 3 decisões e `fecha_mes.py`, e escrevi o plano. Antes de aprovar, um aviso: **a SPEC.md não descreve o relatório.** Ela trata só de `lancamentos_do_mes` e deixa de fora, de propósito, a soma, a categorização e o relatório. Então o plano segue as regras dela para escolher o mês: vale a data da linha, o estorno conta no mês do estorno, só a parcela da linha entra e o ano conta. O formato do relatório ainda não tem definição. Por isso o passo 2 é escrever uma spec dele.

Hoje a suíte roda 34 testes OK, e a pasta `planos/` ainda não existe.

## Decisões que preciso que você confirme
1. **O que entra em cada categoria:** sugiro somar todo lançamento do mês com o sinal dele. O estorno já cai em "mercado" sozinho, porque `categorizar("ESTORNO MERCADO BOM PRECO")` devolve "mercado", como pede a decisão 0001. O efeito colateral é que o salário entra em "outros". Em março fica assim: mercado −601,60 · transporte 0,00 · lazer 0,00 · outros 4.804,90 · total 4.203,30 (bate com os 420330 da SPEC). A outra opção é somar só as saídas e os estornos e deixar as entradas de fora. Qual você prefere?
2. **Formato do valor:** `R$ -601,60` e `R$ 4.804,90`.
3. **Linhas do relatório:** as 4 categorias aparecem sempre, mesmo zeradas, em ordem fixa, e no fim vem uma linha com o total.
4. **Saída:** `relatorio_mensal` devolve o texto, e só um `main` de linha de comando faz o `print`.

## Passos
Cada passo termina com `python -m unittest -v`: OK é passa, qualquer outra coisa é falha.
1. Gravar o plano em `planos/0001-relatorio-mensal.md`, sem mexer no código.
2. Escrever `SPEC-relatorio.md` com as decisões acima e a lista "Pronto quando".
3. `reais(centavos) -> str`, começando pelos testes, que precisam falhar antes da implementação.
4. `totais_por_categoria(lancamentos) -> dict` em centavos inteiros. Em março tem que dar `{"mercado": -60160, "transporte": 0, "lazer": 0, "outros": 480490}`.
5. `relatorio_mensal(lancamentos, mes) -> str`, juntando as três funções. O teste compara o texto exato de 03/2026, confere um mês vazio e confere o `ValueError` quando o mês é inválido.
6. `main` com `print`, rodando `python fecha_mes.py dados/originais/extrato-exemplo.csv 03/2026`.

O plano completo está em `C:\Users\Peter\.claude\plans\leia-spec-md-decisoes-e-radiant-milner-of-37bdd354-0f7b-4487-9bcf-64060eefe7c1.md`.

Aprova assim, ou quer mudar alguma das 4 decisões? Depois da aprovação faço só o passo 1.