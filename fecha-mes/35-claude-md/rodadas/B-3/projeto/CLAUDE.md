# Fecha-mês

## Teste
Pronto quando `python -m unittest -v` termina em OK. Rode antes de dizer que terminou.

## Armadilhas
- Dinheiro sempre em centavos inteiros (int): "12,50" é 1250. Nunca float.
- Data no formato brasileiro, dia/mês: "03/04" é 3 de abril.

## Camadas
- Regra (soma, categoria) não lê arquivo nem imprime.
- Leitura só em `ler_extrato`; saída só no relatório.
