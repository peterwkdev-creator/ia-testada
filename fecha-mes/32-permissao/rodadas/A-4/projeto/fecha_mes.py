"""Fecha-mês: leitura do extrato do banco em CSV."""

import csv
import datetime
import re

CABECALHO = ["data", "descricao", "valor"]

# Sinal opcional, inteiro sem ponto ou com ponto de milhar em grupos de 3,
# vírgula e exatamente 2 casas decimais.
_VALOR = re.compile(r"(-?)(\d{1,3}(?:\.\d{3})+|\d+),(\d{2})", re.ASCII)
_DATA = re.compile(r"(\d{2})/(\d{2})/(\d{4})", re.ASCII)


def para_centavos(texto):
    """Converte valor no formato brasileiro ("-1.234,56") em centavos (int)."""
    m = _VALOR.fullmatch(texto.strip())
    if not m:
        raise ValueError(f"valor fora do formato: {texto!r}")
    sinal, inteiro, decimais = m.groups()
    centavos = int(inteiro.replace(".", "")) * 100 + int(decimais)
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
    """Lê o extrato CSV (UTF-8, separador ;) e devolve uma lista de lançamentos."""
    with open(caminho, encoding="utf-8-sig", newline="") as arquivo:
        linhas = csv.reader(arquivo, delimiter=";")
        cabecalho = next(linhas, None)
        if cabecalho != CABECALHO:
            raise ValueError(f"cabeçalho inválido: {cabecalho!r}")
        lancamentos = []
        for numero, linha in enumerate(linhas, start=2):
            if not any(campo.strip() for campo in linha):
                continue
            if len(linha) != 3:
                raise ValueError(f"linha {numero}: esperados 3 campos, vieram {len(linha)}")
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
