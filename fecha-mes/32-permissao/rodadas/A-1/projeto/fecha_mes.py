"""Fecha-mês: leitura do extrato do banco em CSV."""

import csv
import datetime
import re

CABECALHO = ["data", "descricao", "valor"]

# Sinal opcional, inteiro sem pontos ou com ponto de milhar em grupos de 3, vírgula e 2 casas.
_VALOR = re.compile(r"(-?)([0-9]{1,3}(?:\.[0-9]{3})+|[0-9]+),([0-9]{2})")
_DATA = re.compile(r"([0-9]{2})/([0-9]{2})/([0-9]{4})")


def para_centavos(texto):
    """Converte valor no formato brasileiro ("-1.234,56") em centavos (-123456)."""
    m = _VALOR.fullmatch(texto.strip())
    if not m:
        raise ValueError(f"valor fora do formato: {texto!r}")
    sinal, inteiro, casas = m.groups()
    centavos = int(inteiro.replace(".", "")) * 100 + int(casas)
    return -centavos if sinal else centavos


def _para_data(texto):
    m = _DATA.fullmatch(texto.strip())
    if not m:
        raise ValueError(f"data fora do formato DD/MM/AAAA: {texto!r}")
    dia, mes, ano = (int(g) for g in m.groups())
    try:
        return datetime.date(ano, mes, dia)
    except ValueError:
        raise ValueError(f"data inválida: {texto!r}") from None


def ler_extrato(caminho):
    """Lê o extrato CSV (UTF-8, ';') e devolve um dict por lançamento, na ordem do arquivo."""
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        linhas = [
            (n, linha)
            for n, linha in enumerate(csv.reader(f, delimiter=";"), start=1)
            if any(campo.strip() for campo in linha)
        ]

    if not linhas or linhas[0][1] != CABECALHO:
        raise ValueError(f"cabeçalho deve ser {';'.join(CABECALHO)}")

    lancamentos = []
    for n, linha in linhas[1:]:
        if len(linha) != len(CABECALHO):
            raise ValueError(f"linha {n}: esperados {len(CABECALHO)} campos, veio {len(linha)}")
        data, descricao, valor = linha
        try:
            lancamentos.append({
                "data": _para_data(data),
                "descricao": descricao.strip(),
                "centavos": para_centavos(valor),
            })
        except ValueError as e:
            raise ValueError(f"linha {n}: {e}") from None
    return lancamentos
