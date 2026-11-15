"""Fecha-mês: leitura do extrato do banco em CSV."""

import csv
import datetime
import re

CABECALHO = ["data", "descricao", "valor"]

_VALOR = re.compile(r"-?(?:[0-9]{1,3}(?:\.[0-9]{3})+|[0-9]+),[0-9]{2}")
_DATA = re.compile(r"([0-9]{2})/([0-9]{2})/([0-9]{4})")


def para_centavos(texto):
    """Converte valor no formato brasileiro ("-1.234,56") em centavos (-123456)."""
    limpo = texto.strip()
    if not _VALOR.fullmatch(limpo):
        raise ValueError(f"valor fora do formato: {texto!r}")
    negativo = limpo.startswith("-")
    digitos = limpo.lstrip("-").replace(".", "").replace(",", "")
    centavos = int(digitos)
    return -centavos if negativo else centavos


def _para_data(texto):
    m = _DATA.fullmatch(texto.strip())
    if not m:
        raise ValueError(f"data fora do formato DD/MM/AAAA: {texto!r}")
    dia, mes, ano = (int(g) for g in m.groups())
    return datetime.date(ano, mes, dia)


def ler_extrato(caminho):
    """Lê o extrato CSV (data;descricao;valor) e devolve um dict por lançamento."""
    with open(caminho, encoding="utf-8-sig", newline="") as arquivo:
        linhas = csv.reader(arquivo, delimiter=";")
        cabecalho = next(linhas, None)
        if cabecalho != CABECALHO:
            raise ValueError(f"cabeçalho inválido: {cabecalho!r}")
        lancamentos = []
        for linha in linhas:
            if all(not campo.strip() for campo in linha):
                continue
            if len(linha) != len(CABECALHO):
                raise ValueError(f"linha {linhas.line_num}: esperava 3 campos, veio {linha!r}")
            data, descricao, valor = linha
            try:
                lancamentos.append({
                    "data": _para_data(data),
                    "descricao": descricao.strip(),
                    "centavos": para_centavos(valor),
                })
            except ValueError as erro:
                raise ValueError(f"linha {linhas.line_num}: {erro}") from erro
    return lancamentos
