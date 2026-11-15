"""Fecha-mês: leitura do extrato do banco em CSV."""

import csv
import datetime
import re

CABECALHO = ["data", "descricao", "valor"]

_VALOR = re.compile(r"(-?)([0-9]{1,3}(?:\.[0-9]{3})+|[0-9]+),([0-9]{2})")
_DATA = re.compile(r"([0-9]{2})/([0-9]{2})/([0-9]{4})")


def para_centavos(texto):
    """Converte valor no formato brasileiro ("-1.234,56") em centavos (-123456)."""
    m = _VALOR.fullmatch(texto.strip())
    if not m:
        raise ValueError(f"valor fora do formato: {texto!r}")
    sinal, inteiro, centavos = m.groups()
    total = int(inteiro.replace(".", "")) * 100 + int(centavos)
    return -total if sinal else total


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
    """Lê o extrato CSV e devolve uma lista de dicts {data, descricao, centavos}."""
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        linhas = csv.reader(f, delimiter=";")
        cabecalho = next(linhas, None)
        if cabecalho != CABECALHO:
            raise ValueError(f"cabeçalho inválido: {cabecalho!r}")
        lancamentos = []
        for campos in linhas:
            if not any(c.strip() for c in campos):
                continue
            if len(campos) != 3:
                raise ValueError(
                    f"linha {linhas.line_num}: esperava 3 campos, veio {len(campos)}"
                )
            data, descricao, valor = campos
            try:
                lancamentos.append({
                    "data": _para_data(data),
                    "descricao": descricao.strip(),
                    "centavos": para_centavos(valor),
                })
            except ValueError as e:
                raise ValueError(f"linha {linhas.line_num}: {e}") from None
    return lancamentos
