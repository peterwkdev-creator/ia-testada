"""Fecha-mês: leitura do extrato do banco em CSV."""

import csv
import datetime
import re

_VALOR = re.compile(r"(-?)(\d{1,3}(?:\.\d{3})*|\d+),(\d{2})", re.ASCII)
_DATA = re.compile(r"\d{2}/\d{2}/\d{4}", re.ASCII)
_CABECALHO = ["data", "descricao", "valor"]


def para_centavos(texto):
    """Converte valor no formato brasileiro ("-1.234,56") em centavos (-123456)."""
    m = _VALOR.fullmatch(texto.strip())
    if not m:
        raise ValueError(f"valor fora do formato: {texto!r}")
    sinal, inteiro, decimal = m.groups()
    centavos = int(inteiro.replace(".", "")) * 100 + int(decimal)
    return -centavos if sinal else centavos


def _para_data(texto):
    texto = texto.strip()
    if not _DATA.fullmatch(texto):
        raise ValueError(f"data inválida: {texto!r}")
    return datetime.datetime.strptime(texto, "%d/%m/%Y").date()


def ler_extrato(caminho):
    """Lê o extrato CSV (data;descricao;valor) e devolve um dict por linha."""
    with open(caminho, encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.reader(arquivo, delimiter=";")
        cabecalho = next(leitor, None)
        if cabecalho != _CABECALHO:
            raise ValueError(f"cabeçalho inválido: {cabecalho!r}")
        lancamentos = []
        for numero, linha in enumerate(leitor, start=2):
            if not linha or all(not campo.strip() for campo in linha):
                continue
            if len(linha) != 3:
                raise ValueError(f"linha {numero}: esperados 3 campos, há {len(linha)}")
            data, descricao, valor = linha
            try:
                lancamentos.append({
                    "data": _para_data(data),
                    "descricao": descricao.strip(),
                    "centavos": para_centavos(valor),
                })
            except ValueError as erro:
                raise ValueError(f"linha {numero}: {erro}") from None
    return lancamentos
