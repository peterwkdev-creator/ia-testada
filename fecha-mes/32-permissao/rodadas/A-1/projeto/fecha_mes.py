"""Fecha-mês: leitura do extrato bancário em CSV."""

import csv
import datetime
import re

CABECALHO = ["data", "descricao", "valor"]

# Valor no formato brasileiro: sinal opcional, milhar com ponto, sempre 2 casas.
_VALOR_RE = re.compile(r"(-?)(\d{1,3}(?:\.\d{3})+|\d+),(\d{2})", re.ASCII)


def para_centavos(texto):
    """Converte "-1.234,56" em -123456. Levanta ValueError fora do formato."""
    m = _VALOR_RE.fullmatch(texto)
    if not m:
        raise ValueError(f"valor fora do formato: {texto!r}")
    sinal, inteiro, decimal = m.groups()
    centavos = int(inteiro.replace(".", "")) * 100 + int(decimal)
    return -centavos if sinal else centavos


def _para_data(texto):
    if not re.fullmatch(r"\d{2}/\d{2}/\d{4}", texto, re.ASCII):
        raise ValueError(f"data inválida: {texto!r}")
    dia, mes, ano = texto.split("/")
    try:
        return datetime.date(int(ano), int(mes), int(dia))
    except ValueError:
        raise ValueError(f"data inválida: {texto!r}") from None


def ler_extrato(caminho):
    """Lê o CSV do extrato e devolve um dict por lançamento, na ordem do arquivo."""
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        linhas = [linha for linha in csv.reader(f, delimiter=";") if any(c.strip() for c in linha)]
    if not linhas or linhas[0] != CABECALHO:
        raise ValueError(f"cabeçalho inválido: {linhas[0] if linhas else None!r}")
    lancamentos = []
    for n, linha in enumerate(linhas[1:], start=1):
        if len(linha) != 3:
            raise ValueError(f"lançamento {n}: esperado 3 campos, veio {len(linha)}")
        data, descricao, valor = linha
        lancamentos.append({
            "data": _para_data(data),
            "descricao": descricao.strip(),
            "centavos": para_centavos(valor),
        })
    return lancamentos
