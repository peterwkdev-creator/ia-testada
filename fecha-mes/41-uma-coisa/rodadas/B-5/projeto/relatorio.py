"""Camada de saída: só formata os valores em centavos (int) que a regra devolve.

Não soma, não divide, não lê o extrato e não imprime.
"""


def formatar_reais(centavos):
    """111845 -> "R$ 1.118,45"; -1230 -> "-R$ 12,30"."""
    if isinstance(centavos, bool) or not isinstance(centavos, int):
        raise ValueError(f"centavos deve ser int: {centavos!r}")
    sinal = "-" if centavos < 0 else ""
    digitos = str(abs(centavos)).rjust(3, "0")
    inteiro, fracao = digitos[:-2], digitos[-2:]
    grupos = []
    while len(inteiro) > 3:
        grupos.insert(0, inteiro[-3:])
        inteiro = inteiro[:-3]
    grupos.insert(0, inteiro)
    return f"{sinal}R$ {'.'.join(grupos)},{fracao}"


def linhas_categorias(totais):
    """{"mercado": 84250} -> ["Mercado: R$ 842,50"], em ordem alfabética."""
    return [
        f"{categoria.capitalize()}: {formatar_reais(totais[categoria])}"
        for categoria in sorted(totais)
    ]


def relatorio_texto(mes, totais, total, media):
    """Monta o relatório do mês "MM/AAAA" com os valores prontos da regra.

    `total` e `media` vêm calculados (centavos int); aqui só se formatam.
    """
    titulo = f"Fecha-mês {mes}"
    if not totais:
        return f"{titulo}\nSem lançamentos em {mes}"
    return "\n".join([
        titulo,
        *linhas_categorias(totais),
        f"Total: {formatar_reais(total)}",
        f"Média por dia: {formatar_reais(media)}",
    ])
