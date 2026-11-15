"""Fecha-mês: leitura do extrato do banco em CSV."""

import csv
import datetime
import re

CABECALHO = ["data", "descricao", "valor"]

_VALOR = re.compile(r"-?(?:\d{1,3}(?:\.\d{3})+|\d+),\d{2}")
_DATA = re.compile(r"\d{2}/\d{2}/\d{4}")


def para_centavos(texto):
    """Converte valor no formato brasileiro ("-1.234,56") em centavos (-123456)."""
    if not isinstance(texto, str) or not _VALOR.fullmatch(texto):
        raise ValueError(f"valor fora do formato: {texto!r}")
    negativo = texto.startswith("-")
    centavos = int(texto.lstrip("-").replace(".", "").replace(",", ""))
    return -centavos if negativo else centavos


def _para_data(texto):
    if not _DATA.fullmatch(texto):
        raise ValueError(f"data fora do formato DD/MM/AAAA: {texto!r}")
    try:
        return datetime.datetime.strptime(texto, "%d/%m/%Y").date()
    except ValueError:
        raise ValueError(f"data inválida: {texto!r}") from None


def ler_extrato(caminho):
    """Lê o extrato CSV e devolve uma lista de dicts {data, descricao, centavos}."""
    with open(caminho, encoding="utf-8-sig", newline="") as arquivo:
        linhas = csv.reader(arquivo, delimiter=";")
        cabecalho = next(linhas, None)
        if cabecalho != CABECALHO:
            raise ValueError(f"cabeçalho inválido: {cabecalho!r}")
        lancamentos = []
        for linha in linhas:
            if not "".join(linha).strip():
                continue
            if len(linha) != len(CABECALHO):
                raise ValueError(
                    f"linha {linhas.line_num}: esperadas 3 colunas, veio {linha!r}"
                )
            data, descricao, valor = linha
            lancamentos.append(
                {
                    "data": _para_data(data),
                    "descricao": descricao.strip(),
                    "centavos": para_centavos(valor),
                }
            )
    return lancamentos
