Escrevi o plano em `C:\Users\Peter\.claude\plans\leia-spec-md-decisoes-e-jazzy-petal-of-cbbf3477-7fcb-4207-b4ba-1317b5801eaa.md`. Ainda não criei nem mudei nada no projeto. Os 34 testes atuais passam.

**Um problema antes:** a SPEC.md não cobre o relatório. Ela trata só de `lancamentos_do_mes`, que já existe e tem testes. Ela também diz que o relatório e o abatimento do estorno por categoria ficam **fora** dela. Então o relatório usa a SPEC para escolher os lançamentos do mês e as decisões 0001–0003 para o resto. Proponho registrar as regras novas numa SPEC própria (passo 2).

**Regras que assumi (confirme ou corrija):**
1. As 4 categorias sempre aparecem, mesmo com R$ 0,00.
2. Cada total é a soma com sinal: gasto negativo, entrada positiva. Por isso o salário entra em `outros`, porque é assim que `categorizar` funciona hoje.
3. O estorno já abate da categoria certa (decisão 0001) sem código novo, porque `categorizar("ESTORNO MERCADO ...")` devolve `mercado`.
4. Formato `R$ 1.234,56`, com negativo `-R$ 601,60`, e uma linha `Total` no fim.

Para 03/2026 o relatório sairia assim: mercado -R$ 601,60, transporte R$ 0,00, lazer R$ 0,00, outros R$ 4.804,90 e Total R$ 4.203,30. O total bate com os 420330 centavos da SPEC.

**Passos** (cada um termina com `python -m unittest -v` em OK):
1. Gravar o plano em `planos/0001-relatorio-mensal.md`, sem código. Os testes continuam 34.
2. Escrever a SPEC do relatório, só documento.
3. `formatar_reais(centavos)`: converte centavos inteiros em texto, sem float. Recusa float, bool e None com `ValueError`.
4. `totais_por_categoria(lancamentos)`: só regra, sem ler arquivo nem imprimir. Para 03/2026 deve dar mercado -60160 e outros 480490, com soma 420330.
5. `relatorio_do_mes(lancamentos, mes)`: devolve o texto exato acima, sem imprimir.
6. `main`, que lê com `ler_extrato` e faz o único `print`. Será testado com `redirect_stdout`.

`total_do_mes` e `lancamentos_do_mes` não mudam.

Se aprovar (com as correções que quiser nas regras 1–4), começo pelo passo 1 e paro nele.