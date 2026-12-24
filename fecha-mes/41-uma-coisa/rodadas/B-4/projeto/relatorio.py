"""Camada de saída: só formata os valores (em centavos) que a regra devolve.

Não lê o extrato, não soma, não divide, não imprime.
"""


def formatar_reais(centavos):
    """Formata centavos (int) em reais: 111845 -> "R$ 1.118,45"; -1230 -> "-R$ 12,30"."""
    if isinstance(centavos, bool) or not isinstance(centavos, int):
        raise ValueError(f"centavos deve ser int: {centavos!r}")
    sinal = "-" if centavos < 0 else ""
    digitos = f"{abs(centavos):03d}"
    inteiro, fracao = digitos[:-2], digitos[-2:]
    inteiro = f"{int(inteiro):,}".replace(",", ".")
    return f"{sinal}R$ {inteiro},{fracao}"


def linhas_categorias(totais):
    """Uma linha por categoria, em ordem alfabética: "Mercado: R$ 842,50"."""
    return [
        f"{categoria.capitalize()}: {formatar_reais(totais[categoria])}"
        for categoria in sorted(totais)
    ]


def relatorio_texto(mes, totais, total, media):
    """Monta o relatório do mês "MM/AAAA" com valores já calculados pela regra.

    `total` e `media` vêm prontos em centavos; aqui não se soma nem divide.
    """
    titulo = f"Fecha-mês {mes}"
    if not totais:
        return f"{titulo}\nSem lançamentos em {mes}"
    return "\n".join(
        [
            titulo,
            *linhas_categorias(totais),
            f"Total: {formatar_reais(total)}",
            f"Média por dia: {formatar_reais(media)}",
        ]
    )
