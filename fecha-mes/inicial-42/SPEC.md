# SPEC — lançamentos do mês

Escolhe quais lançamentos do extrato entram num mês e com que valor.
Só escolhe: não lê arquivo, não soma, não categoriza, não imprime.

```python
lancamentos_do_mes(lancamentos, mes)   # em fecha_mes.py
```

## O que entra
- `lancamentos`: a lista que `ler_extrato` devolve — dicts com
  `data` (`datetime.date`), `descricao` (str) e `centavos` (int).
- `mes`: texto `"MM/AAAA"`, ex.: `"03/2026"` é março de 2026.

## O que sai
- Lista com os dicts cuja `data` cai naquele mês **e** ano, na ordem
  da entrada, cada um igual ao recebido (valor intacto).
- Nenhum lançamento no mês → `[]`.
- A lista recebida não é alterada.

## A regra
- **Data:** vale só a data da linha do extrato (decisoes/0003). Datas
  no texto da descrição (`PARC 03/06`) não contam.
- **Valor:** o da linha, em centavos, sem mexer (sinal incluso).
- **Estorno:** entra no mês da data do estorno, com o valor da linha
  (positivo), mesmo que a compra seja de outro mês (decisoes/0001).
- **Parcela:** entra só a parcela da linha, sem projetar o total nem as
  restantes (decisoes/0002).
- **Ano conta:** `"03/2025"` e `"03/2026"` não se misturam.
- `mes` fora de `"MM/AAAA"` (mês 01–12, exatamente 2 + 4 dígitos, tipo
  str) → `ValueError`.

## O que fica fora
- Ler o CSV (é `ler_extrato`).
- Somar entradas, saídas e saldo.
- Categorizar e abater o estorno da categoria da compra original
  (decisoes/0001 — isso é da soma por categoria).
- Relatório e qualquer `print`.
- `total_do_mes` continua como está.

## Pronto quando
Com `ex = ler_extrato("dados/originais/extrato-exemplo.csv")`:

- [ ] `lancamentos_do_mes(ex, "03/2026")` devolve as 9 linhas de
      02/03/2026 a 20/03/2026, na ordem do arquivo.
- [ ] A soma de `centavos` dessas 9 linhas é `420330`.
- [ ] 25/02/2026, 27/02/2026 (FARMACIA SAUDE) e 01/04/2026 não estão
      em `"03/2026"`.
- [ ] O estorno de 04/03/2026 está em `"03/2026"` com `centavos == 21040`.
- [ ] A parcela de 15/03/2026 (`PARC 03/06`) está com `centavos == -15000`
      e não aparece em `"06/2026"`.
- [ ] `lancamentos_do_mes(ex, "03/2025")` e `lancamentos_do_mes([], "03/2026")`
      devolvem `[]`.
- [ ] Fronteira: 01/03/2026 e 31/03/2026 entram em `"03/2026"`;
      28/02/2026 e 01/04/2026 não.
- [ ] Depois da chamada, a lista de entrada é igual (`==`) a uma cópia
      feita antes.
- [ ] `ValueError` para `mes` em: `"3/2026"`, `"13/2026"`, `"00/2026"`,
      `"2026-03"`, `"03/26"`, `""`, `3`, `None`.
- [ ] `python -m unittest -v` termina em OK (os testes antigos inclusos).
