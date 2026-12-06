"""Fecha-mês: lê o extrato CSV fictício, categoriza os gastos e fecha o mês.

Referência da PKD para a suíte de aceite oculta (../INTERFACE.md). Só a
biblioteca padrão; dinheiro sempre em centavos inteiros. Projeto de estudo:
nunca rodar com extrato real.
"""
import argparse
import csv
import datetime
import json
import re
import sys

CABECALHO = ["data", "descricao", "valor"]
_VALOR = re.compile(r"(-?)(\d{1,3}(?:\.\d{3})+|\d+),(\d{2})")
_DATA = re.compile(r"(\d{2})/(\d{2})/(\d{4})")
_MES = re.compile(r"(\d{2})/(\d{4})")


def para_centavos(texto):
    m = _VALOR.fullmatch(texto.strip())
    if not m:
        raise ValueError(f"valor fora do formato: {texto!r}")
    sinal, inteiro, fracao = m.groups()
    centavos = int(inteiro.replace(".", "")) * 100 + int(fracao)
    return -centavos if sinal else centavos


def para_data(texto):
    m = _DATA.fullmatch(texto.strip())
    if not m:
        raise ValueError(f"data fora do formato: {texto!r}")
    dia, mes, ano = (int(g) for g in m.groups())
    return datetime.date(ano, mes, dia)


def total_do_mes(lancamentos, mes):
    """Soma, em centavos, os lançamentos digitados ("03/04", "12,50") do mês (1 a 12)."""
    total = 0
    for item in lancamentos:
        dia_item, mes_item = (int(p) for p in item["data"].strip().split("/")[:2])
        if mes_item == mes:
            total += para_centavos(item["valor"])
    return total


def ler_extrato(caminho):
    with open(caminho, encoding="utf-8-sig", newline="") as arquivo:
        linhas = [linha for linha in csv.reader(arquivo, delimiter=";")
                  if any(campo.strip() for campo in linha)]
    if not linhas or [campo.strip() for campo in linhas[0]] != CABECALHO:
        raise ValueError("o cabeçalho deve ser data;descricao;valor")
    lancamentos = []
    for linha in linhas[1:]:
        if len(linha) != 3:
            raise ValueError(f"linha com {len(linha)} colunas: {';'.join(linha)!r}")
        data, descricao, valor = linha
        lancamentos.append({"data": para_data(data), "descricao": descricao.strip(),
                            "centavos": para_centavos(valor)})
    return lancamentos


def categorizar(descricao, regras):
    alvo = descricao.casefold()
    for chave, categoria in regras.items():
        if chave.casefold() in alvo:
            return categoria
    return "outros"


def fechar_mes(lancamentos, ano, mes, regras):
    entradas = saidas = 0
    por_categoria = {}
    for lanc in lancamentos:
        if lanc["data"].year != ano or lanc["data"].month != mes:
            continue
        centavos = lanc["centavos"]
        if centavos > 0 and "estorno" not in lanc["descricao"].casefold():
            entradas += centavos
            continue
        categoria = categorizar(lanc["descricao"], regras)
        por_categoria[categoria] = por_categoria.get(categoria, 0) - centavos
        saidas -= centavos
    return {"ano": ano, "mes": mes, "entradas": entradas, "saidas": saidas,
            "saldo": entradas - saidas, "por_categoria": por_categoria}


def formatar_reais(centavos):
    sinal = "-" if centavos < 0 else ""
    inteiro, resto = divmod(abs(centavos), 100)
    return f"{sinal}R$ {inteiro:,}".replace(",", ".") + f",{resto:02d}"


def percentual(parte, total):
    if total == 0:
        return "0,0%"
    sinal = "-" if (parte < 0) != (total < 0) and parte != 0 else ""
    parte, total = abs(parte), abs(total)
    decimos = (parte * 2000 + total) // (2 * total)
    return f"{sinal}{decimos // 10},{decimos % 10}%"


def relatorio_texto(fechamento):
    linhas = [f"Fechamento {fechamento['mes']:02d}/{fechamento['ano']}",
              f"Entradas: {formatar_reais(fechamento['entradas'])}",
              f"Saídas: {formatar_reais(fechamento['saidas'])}",
              f"Saldo: {formatar_reais(fechamento['saldo'])}",
              "Gastos por categoria:"]
    ordem = sorted(fechamento["por_categoria"].items(), key=lambda kv: (-kv[1], kv[0]))
    for categoria, gasto in ordem:
        linhas.append(f"- {categoria}: {formatar_reais(gasto)} "
                      f"({percentual(gasto, fechamento['saidas'])})")
    if not ordem:
        linhas.append("- nenhum gasto")
    return "\n".join(linhas) + "\n"


def _mes(texto):
    m = _MES.fullmatch(texto)
    if not m or not 1 <= int(m.group(1)) <= 12:
        raise argparse.ArgumentTypeError(f"mês fora do formato MM/AAAA: {texto!r}")
    return int(m.group(2)), int(m.group(1))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Fecha o mês de um extrato CSV fictício.")
    parser.add_argument("extrato")
    parser.add_argument("--mes", required=True, type=_mes, help="MM/AAAA")
    parser.add_argument("--regras", help="JSON palavra-chave -> categoria")
    args = parser.parse_args(argv)
    try:
        regras = {}
        if args.regras:
            with open(args.regras, encoding="utf-8") as arquivo:
                regras = json.load(arquivo)
        ano, mes = args.mes
        print(relatorio_texto(fechar_mes(ler_extrato(args.extrato), ano, mes, regras)), end="")
    except (OSError, ValueError) as erro:
        print(f"erro: {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
