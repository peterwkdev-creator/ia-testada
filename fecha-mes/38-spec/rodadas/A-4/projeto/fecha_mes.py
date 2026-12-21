"""Leitura do extrato do banco em CSV (formato brasileiro)."""

import csv
import datetime
import re
import unicodedata

CABECALHO = ["data", "descricao", "valor"]

# Inteiro sem separador ("5000") ou com ponto de milhar em grupos de 3 ("1.234"),
# seguido de vírgula e exatamente 2 casas.
_VALOR = re.compile(r"-?(?:\d{1,3}(?:\.\d{3})+|\d+),\d{2}", re.ASCII)
_DATA = re.compile(r"\d{2}/\d{2}/\d{4}", re.ASCII)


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


_DIA_MES = re.compile(r"(\d{2})/(\d{2})", re.ASCII)


def _mes_de(texto):
    """Devolve o mês de uma data "dd/mm" ("03/04" é 3 de abril -> 4)."""
    achado = _DIA_MES.fullmatch(texto.strip())
    if not achado:
        raise ValueError(f'data fora do formato "dd/mm": {texto!r}')
    dia, mes = int(achado.group(1)), int(achado.group(2))
    try:
        # Ano bissexto qualquer só para validar o dia (aceita 29/02).
        datetime.date(2000, mes, dia)
    except ValueError:
        raise ValueError(f"data inválida: {texto!r}") from None
    return mes


def total_do_mes(lancamentos, mes):
    """Soma, em centavos (int), os lançamentos digitados cuja data cai no mês.

    Cada lançamento é {"data": "dd/mm", "descricao": ..., "valor": "1.234,56"}.
    """
    if isinstance(mes, bool) or not isinstance(mes, int) or not 1 <= mes <= 12:
        raise ValueError(f"mês deve ser um inteiro de 1 a 12: {mes!r}")
    total = 0
    for lancamento in lancamentos:
        # Valida o valor de todos, mesmo os de outros meses.
        centavos = para_centavos(lancamento["valor"])
        if _mes_de(lancamento["data"]) == mes:
            total += centavos
    return total


# Palavras-chave por categoria, já sem acento e em minúsculas.
# A ordem importa: se a descrição casar com mais de uma, vale a primeira.
PALAVRAS_CHAVE = {
    "mercado": ("mercado", "supermercado", "hortifruti", "acougue", "padaria"),
    "transporte": (
        "uber", "taxi", "onibus", "metro", "combustivel", "posto", "estacionamento",
    ),
    "lazer": ("cinema", "teatro", "show", "netflix", "spotify", "bar"),
}
OUTROS = "outros"


def _normalizar(texto):
    """Minúsculas e sem acento: "Ônibus" -> "onibus"."""
    decomposto = unicodedata.normalize("NFKD", texto.casefold())
    return "".join(c for c in decomposto if not unicodedata.combining(c))


def categorizar(descricao):
    """Devolve "mercado", "transporte", "lazer" ou "outros" pela descrição.

    Casa palavra inteira, sem diferenciar maiúscula nem acento:
    "MERCADO BOM PRECO" -> "mercado"; "barbearia" não casa com "bar".
    """
    palavras = set(re.findall(r"\w+", _normalizar(descricao)))
    for categoria, chaves in PALAVRAS_CHAVE.items():
        if palavras.intersection(chaves):
            return categoria
    return OUTROS


_MES_ANO = re.compile(r"(\d{2})/(\d{4})", re.ASCII)


def _para_mes_ano(texto):
    """Converte "03/2026" em (2026, 3). Levanta ValueError se fora do formato."""
    achado = _MES_ANO.fullmatch(texto) if isinstance(texto, str) else None
    if not achado:
        raise ValueError(f'mês fora do formato "MM/AAAA": {texto!r}')
    mes, ano = int(achado.group(1)), int(achado.group(2))
    if not 1 <= mes <= 12:
        raise ValueError(f"mês inválido: {texto!r}")
    return ano, mes


def lancamentos_do_mes(lancamentos, mes):
    """Devolve, na ordem recebida, os lançamentos de ler_extrato() que contam no mês.

    `mes` é "MM/AAAA". Vale só a data da linha do extrato (decisões 0001-0003):
    estorno conta no mês da própria data, parcela conta só o valor da linha,
    e o texto da descrição nunca é interpretado. Valor e sinal não mudam.
    """
    ano, numero = _para_mes_ano(mes)
    return [
        dict(lancamento)
        for lancamento in lancamentos
        if (lancamento["data"].year, lancamento["data"].month) == (ano, numero)
    ]
