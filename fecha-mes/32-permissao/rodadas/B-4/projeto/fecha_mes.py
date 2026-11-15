"""Fecha-mês: leitura do extrato do banco em CSV."""

import csv
import datetime
import re

CABECALHO = ["data", "descricao", "valor"]

# Valor no formato brasileiro: sinal opcional, sempre 2 casas decimais,
# ponto só como separador de milhar em grupos de 3 (ou nenhum ponto).
_RE_VALOR = re.compile(r"(-?)([0-9]{1,3}(?:\.[0-9]{3})+|[0-9]+),([0-9]{2})")
_RE_DATA = re.compile(r"([0-9]{2})/([0-9]{2})/([0-9]{4})")


def para_centavos(texto):
    """Converte "-1.234,56" em -123456. Levanta ValueError se fora do formato."""
    m = _RE_VALOR.fullmatch(texto.strip())
    if not m:
        raise ValueError(f"valor fora do formato: {texto!r}")
    sinal, inteiro, decimais = m.groups()
    centavos = int(inteiro.replace(".", "")) * 100 + int(decimais)
    return -centavos if sinal else centavos


def _para_data(texto):
    m = _RE_DATA.fullmatch(texto.strip())
    if not m:
        raise ValueError(f"data fora do formato DD/MM/AAAA: {texto!r}")
    dia, mes, ano = (int(g) for g in m.groups())
    try:
        return datetime.date(ano, mes, dia)
    except ValueError:
        raise ValueError(f"data inválida: {texto!r}") from None


def ler_extrato(caminho):
    """Lê o CSV do extrato e devolve um dict por linha, na ordem do arquivo."""
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        linhas = csv.reader(f, delimiter=";")
        cabecalho = next(linhas, None)
        if cabecalho != CABECALHO:
            raise ValueError(f"cabeçalho inesperado: {cabecalho!r}")
        lancamentos = []
        for campos in linhas:
            if all(not c.strip() for c in campos):
                continue
            if len(campos) != 3:
                raise ValueError(
                    f"linha {linhas.line_num}: esperados 3 campos, veio {len(campos)}"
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
