"""Camada de saída: formata em texto os valores que a regra já calculou.

Recebe centavos (int) prontos; não soma, não divide, não lê o extrato e
não imprime.
"""


def formatar_reais(centavos):
    """Formata centavos em reais: 111845 -> "R$ 1.118,45"; -1230 -> "-R$ 12,30"."""
    if isinstance(centavos, bool) or not isinstance(centavos, int):
        raise ValueError(f"centavos deve ser int: {centavos!r}")
    sinal = "-" if centavos < 0 else ""
    reais, resto = divmod(abs(centavos), 100)
    milhar = f"{reais:,}".replace(",", ".")
    return f"{sinal}R$ {milhar},{resto:02d}"


def linhas_categorias(totais):
    """Uma linha por categoria, em ordem alfabética: "Mercado: R$ 842,50"."""
    return [
        f"{categoria.capitalize()}: {formatar_reais(totais[categoria])}"
        for categoria in sorted(totais)
    ]


def relatorio_texto(mes, totais, total, media):
    """Relatório do mês "MM/AAAA" com os totais, o total e a média já calculados."""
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
