"""Leitura do extrato do banco em CSV para o fechamento do mês."""

import csv
import datetime
import re

CABECALHO = ["data", "descricao", "valor"]

_VALOR = re.compile(r"-?(?:[0-9]{1,3}(?:\.[0-9]{3})+|[0-9]+),[0-9]{2}")
_DATA = re.compile(r"[0-9]{2}/[0-9]{2}/[0-9]{4}")


def para_centavos(texto):
    """Converte valor no formato brasileiro ("-1.234,56") em centavos (-123456)."""
    valor = texto.strip()
    if not _VALOR.fullmatch(valor):
        raise ValueError(f"valor fora do formato: {texto!r}")
    return int(valor.replace(".", "").replace(",", ""))


def _para_data(texto):
    if not _DATA.fullmatch(texto):
        raise ValueError(f"data fora do formato DD/MM/AAAA: {texto!r}")
    try:
        return datetime.datetime.strptime(texto, "%d/%m/%Y").date()
    except ValueError:
        raise ValueError(f"data inválida: {texto!r}") from None


def ler_extrato(caminho):
    """Lê o CSV do extrato e devolve um dict por lançamento, na ordem do arquivo."""
    with open(caminho, encoding="utf-8-sig", newline="") as arquivo:
        linhas = csv.reader(arquivo, delimiter=";")
        cabecalho = next(linhas, None)
        if cabecalho != CABECALHO:
            raise ValueError(f"cabeçalho inesperado: {cabecalho!r}")

        lancamentos = []
        for linha in linhas:
            if not "".join(linha).strip():
                continue
            if len(linha) != len(CABECALHO):
                raise ValueError(
                    f"linha {linhas.line_num}: esperava 3 campos, veio {len(linha)}"
                )
            data, descricao, valor = linha
            try:
                lancamentos.append(
                    {
                        "data": _para_data(data),
                        "descricao": descricao.strip(),
                        "centavos": para_centavos(valor),
                    }
                )
            except ValueError as erro:
                raise ValueError(f"linha {linhas.line_num}: {erro}") from None
        return lancamentos
