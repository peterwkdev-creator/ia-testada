"""Leitura do extrato do banco em CSV para o fechamento do mês."""

import csv
import datetime
import re

CABECALHO = ["data", "descricao", "valor"]

# Sempre 2 casas; ponto só como separador de milhar, em grupos de 3.
_VALOR = re.compile(r"(-?)([0-9]{1,3}(?:\.[0-9]{3})+|[0-9]+),([0-9]{2})")
_DATA = re.compile(r"([0-9]{2})/([0-9]{2})/([0-9]{4})")


def para_centavos(texto):
    """Converte "-1.234,56" em -123456. Levanta ValueError se fora do formato."""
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
    return datetime.date(ano, mes, dia)


def ler_extrato(caminho):
    """Lê o CSV do extrato e devolve um dict por lançamento, na ordem do arquivo."""
    with open(caminho, encoding="utf-8-sig", newline="") as arquivo:
        linhas = csv.reader(arquivo, delimiter=";")
        cabecalho = next(linhas, None)
        if cabecalho != CABECALHO:
            raise ValueError(f"cabeçalho inválido: {cabecalho!r}")
        lancamentos = []
        for campos in linhas:
            if all(not c.strip() for c in campos):
                continue
            if len(campos) != 3:
                raise ValueError(
                    f"linha {linhas.line_num}: esperados 3 campos, há {len(campos)}"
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
