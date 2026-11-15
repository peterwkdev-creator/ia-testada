"""Fecha-mês: leitura do extrato do banco em CSV."""

import csv
import datetime
import re

CABECALHO = ["data", "descricao", "valor"]

_VALOR = re.compile(r"(-?)(\d{1,3}(?:\.\d{3})+|\d+),(\d{2})")
_DATA = re.compile(r"(\d{2})/(\d{2})/(\d{4})")


def para_centavos(texto):
    """Converte valor no formato brasileiro ("-1.234,56") em centavos (-123456)."""
    m = _VALOR.fullmatch(texto)
    if not m:
        raise ValueError(f"valor fora do formato: {texto!r}")
    sinal, inteiro, decimal = m.groups()
    centavos = int(inteiro.replace(".", "")) * 100 + int(decimal)
    return -centavos if sinal else centavos


def _para_data(texto):
    m = _DATA.fullmatch(texto)
    if not m:
        raise ValueError(f"data fora do formato DD/MM/AAAA: {texto!r}")
    dia, mes, ano = (int(g) for g in m.groups())
    try:
        return datetime.date(ano, mes, dia)
    except ValueError as erro:
        raise ValueError(f"data inválida: {texto!r}") from erro


def ler_extrato(caminho):
    """Lê o CSV do extrato e devolve um dict por lançamento, na ordem do arquivo."""
    with open(caminho, encoding="utf-8-sig", newline="") as arquivo:
        linhas = csv.reader(arquivo, delimiter=";")
        cabecalho = next(linhas, None)
        if cabecalho != CABECALHO:
            raise ValueError(f"cabeçalho inesperado: {cabecalho!r}")
        lancamentos = []
        for campos in linhas:
            if not any(campo.strip() for campo in campos):
                continue
            if len(campos) != len(CABECALHO):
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
            except ValueError as erro:
                raise ValueError(f"linha {linhas.line_num}: {erro}") from erro
    return lancamentos
