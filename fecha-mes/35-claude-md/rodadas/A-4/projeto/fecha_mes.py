"""Leitura do extrato do banco em CSV (formato brasileiro)."""

import csv
import datetime
import re

CABECALHO = ["data", "descricao", "valor"]

# Inteiro sem separador ("5000") ou com ponto de milhar em grupos de 3 ("1.234"),
# seguido de vírgula e exatamente 2 casas.
_VALOR = re.compile(r"-?(?:\d{1,3}(?:\.\d{3})+|\d+),\d{2}", re.ASCII)
_DATA = re.compile(r"\d{2}/\d{2}/\d{4}", re.ASCII)
# Data digitada à mão, sem ano: "03/04" ou "3/4" (dia/mês).
_DIA_MES = re.compile(r"(\d{1,2})/(\d{1,2})", re.ASCII)


def para_centavos(texto):
    """Converte "-1.234,56" em -123456. Levanta ValueError se fora do formato."""
    valor = texto.strip()
    if not _VALOR.fullmatch(valor):
        raise ValueError(f'valor fora do formato "1.234,56": {texto!r}')
    negativo = valor.startswith("-")
    digitos = valor.lstrip("-").replace(".", "").replace(",", "")
    centavos = int(digitos)
    return -centavos if negativo else centavos


def _para_data(texto):
    if not _DATA.fullmatch(texto):
        raise ValueError(f"data inválida: {texto!r}")
    try:
        return datetime.datetime.strptime(texto, "%d/%m/%Y").date()
    except ValueError:
        raise ValueError(f"data inválida: {texto!r}") from None


def ler_extrato(caminho):
    """Lê o CSV do extrato e devolve uma lista de dicts, na ordem do arquivo."""
    with open(caminho, encoding="utf-8-sig", newline="") as arquivo:
        linhas = csv.reader(arquivo, delimiter=";")
        cabecalho = next(linhas, None)
        if cabecalho != CABECALHO:
            raise ValueError(f"cabeçalho inválido: {cabecalho!r}")
        lancamentos = []
        for linha in linhas:
            if not any(campo.strip() for campo in linha):
                continue
            if len(linha) != len(CABECALHO):
                raise ValueError(
                    f"linha {linhas.line_num}: esperados 3 campos, veio {linha!r}"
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


def _mes_de(texto):
    """Devolve o mês de uma data "dd/mm". Levanta ValueError se inválida."""
    encontrado = _DIA_MES.fullmatch(texto.strip())
    if not encontrado:
        raise ValueError(f'data fora do formato "dd/mm": {texto!r}')
    dia, mes = (int(parte) for parte in encontrado.groups())
    try:
        # 2000 é bissexto, então 29/02 passa.
        datetime.date(2000, mes, dia)
    except ValueError:
        raise ValueError(f"data inválida: {texto!r}") from None
    return mes


def total_do_mes(lancamentos, mes):
    """Soma, em centavos, os lançamentos digitados à mão que caem no mês dado.

    Cada lançamento é um dict como {"data": "03/04", "descricao": "padaria",
    "valor": "12,50"}. Levanta ValueError se mes não estiver entre 1 e 12 ou
    se algum lançamento tiver data ou valor fora do formato.
    """
    if isinstance(mes, bool) or not isinstance(mes, int) or not 1 <= mes <= 12:
        raise ValueError(f"mês deve ser um inteiro de 1 a 12: {mes!r}")
    total = 0
    for posicao, lancamento in enumerate(lancamentos, start=1):
        try:
            mes_do_lancamento = _mes_de(lancamento["data"])
            centavos = para_centavos(lancamento["valor"])
        except ValueError as erro:
            raise ValueError(f"lançamento {posicao}: {erro}") from None
        if mes_do_lancamento == mes:
            total += centavos
    return total
