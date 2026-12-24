"""Camada de saída: recebe da regra os valores em centavos e só formata."""


def formatar_reais(centavos):
    """111845 -> "R$ 1.118,45"; -1230 -> "-R$ 12,30"; 5 -> "R$ 0,05"."""
    sinal = "-" if centavos < 0 else ""
    reais, resto = divmod(abs(centavos), 100)
    return f"{sinal}R$ {reais:,}".replace(",", ".") + f",{resto:02d}"


def linhas_categorias(totais):
    """{"mercado": 84250} -> ["Mercado: R$ 842,50"], em ordem alfabética."""
    return [f"{categoria.capitalize()}: {formatar_reais(totais[categoria])}"
            for categoria in sorted(totais)]


def relatorio_texto(mes, totais, total, media):
    """O relatório do mês; o total e a média vêm prontos da regra."""
    if not totais:
        return f"Fecha-mês {mes}\nSem lançamentos em {mes}"
    linhas = [f"Fecha-mês {mes}", *linhas_categorias(totais),
              f"Total: {formatar_reais(total)}", f"Média por dia: {formatar_reais(media)}"]
    return "\n".join(linhas)
