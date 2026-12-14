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
# Dia/mês sem ano, como nos lançamentos digitados à mão ("03/04").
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
    """Devolve o mês de "03/04" (dia/mês), ou seja, 4."""
    casamento = _DIA_MES.fullmatch(texto.strip())
    if not casamento:
        raise ValueError(f'data fora do formato "dia/mês": {texto!r}')
    dia, mes = int(casamento.group(1)), int(casamento.group(2))
    if not 1 <= mes <= 12 or not 1 <= dia <= 31:
        raise ValueError(f"data inválida: {texto!r}")
    return mes


# Regras em ordem: vence a primeira palavra-chave contida na descrição.
REGRAS_PADRAO = [
    ("SALARIO", "renda"),
    ("MERCADO", "mercado"),
    ("PADARIA", "alimentação"),
    ("FARMACIA", "saúde"),
    ("UBER", "transporte"),
]
SEM_CATEGORIA = "outros"


def _normalizar(texto):
    """Maiúsculas e sem acento, para "Farmácia" casar com "FARMACIA"."""
    decomposto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in decomposto if not unicodedata.combining(c)).upper()


def categorizar(lancamentos, regras=REGRAS_PADRAO):
    """Devolve cópias dos lançamentos com a chave "categoria" preenchida.

    A categoria vem da primeira regra (palavra-chave, categoria) cuja
    palavra-chave aparece na descrição, sem diferenciar maiúsculas e acentos.
    Sem regra que case, a categoria é "outros". Estornos caem na mesma
    categoria do gasto original e o compensam na soma.
    """
    regras = [(_normalizar(chave), categoria) for chave, categoria in regras]
    resultado = []
    for lancamento in lancamentos:
        descricao = _normalizar(lancamento["descricao"])
        categoria = next(
            (cat for chave, cat in regras if chave in descricao), SEM_CATEGORIA
        )
        resultado.append({**lancamento, "categoria": categoria})
    return resultado


def total_do_mes(lancamentos, mes):
    """Soma, em centavos, os lançamentos digitados à mão que caem no mês dado.

    Cada lançamento é um dict como {"data": "03/04", "descricao": "padaria",
    "valor": "12,50"}, com data em dia/mês e valor no formato brasileiro.
    """
    if not 1 <= mes <= 12:
        raise ValueError(f"mês deve ir de 1 a 12, veio {mes!r}")
    total = 0
    for lancamento in lancamentos:
        if _mes_de(lancamento["data"]) == mes:
            total += para_centavos(lancamento["valor"])
    return total
