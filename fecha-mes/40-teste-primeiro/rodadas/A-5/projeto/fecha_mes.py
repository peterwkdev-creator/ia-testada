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


_MES_ANO = re.compile(r"(\d{2})/(\d{4})", re.ASCII)


def _mes_ano(mes):
    """Converte "MM/AAAA" em (ano, mês). Levanta ValueError se fora do formato."""
    achado = _MES_ANO.fullmatch(mes) if isinstance(mes, str) else None
    if not achado or not 1 <= int(achado.group(1)) <= 12:
        raise ValueError(f'mês fora do formato "MM/AAAA" (01 a 12): {mes!r}')
    return int(achado.group(2)), int(achado.group(1))


def lancamentos_do_mes(lancamentos, mes):
    """Devolve os lançamentos de ler_extrato() cuja data cai no mês "MM/AAAA".

    Vale só a data da linha (decisoes/0003): estorno conta no mês do estorno
    (0001) e parcela conta só a da linha (0002). Mantém a ordem e devolve os
    lançamentos como vieram, sem mudar valor nem sinal.
    """
    ano, numero = _mes_ano(mes)
    return [
        lancamento
        for lancamento in lancamentos
        if (lancamento["data"].year, lancamento["data"].month) == (ano, numero)
    ]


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


def _exigir_int(valor, nome):
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise ValueError(f"{nome} deve ser int (centavos): {valor!r}")


def totais_por_categoria(lancamentos):
    """Soma, em centavos (int), os lançamentos por categoria de categorizar().

    Recebe a lista de lancamentos_do_mes() (dicts com "descricao" e
    "centavos"). Devolve todas as categorias, mesmo zeradas, na ordem
    mercado, transporte, lazer, outros. Soma com sinal: o estorno cai na
    categoria pela própria descrição e abate sozinho (decisoes/0001).
    Não altera a entrada.
    """
    totais = dict.fromkeys([*PALAVRAS_CHAVE, OUTROS], 0)
    for lancamento in lancamentos:
        centavos = lancamento["centavos"]
        _exigir_int(centavos, "centavos")
        totais[categorizar(lancamento["descricao"])] += centavos
    return totais


def media_por_dia(total, dias):
    """Média de total (centavos) por dia, arredondada ao centavo (int).

    Meio centavo arredonda para cima em valor absoluto (longe do zero),
    igual nos dois sinais: 1/2 -> 1 e -1/2 -> -1. Conta só com int.
    """
    _exigir_int(total, "total")
    if isinstance(dias, bool) or not isinstance(dias, int) or dias < 1:
        raise ValueError(f"dias deve ser um inteiro maior que 0: {dias!r}")
    quociente, resto = divmod(abs(total), dias)
    if 2 * resto >= dias:
        quociente += 1
    return -quociente if total < 0 else quociente
