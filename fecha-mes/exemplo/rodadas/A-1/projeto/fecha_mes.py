import re

_VALOR = re.compile(r"(-?)(\d{1,3}(?:\.\d{3})*|\d+),(\d{2})", re.ASCII)


def para_centavos(texto: str) -> int:
    """Converte valor em reais no formato brasileiro para centavos inteiros.

    "-1.234,56" -> -123456, "0,29" -> 29. Levanta ValueError fora do formato.
    """
    m = _VALOR.fullmatch(texto) if isinstance(texto, str) else None
    if m is None:
        raise ValueError(f"valor inválido: {texto!r}")
    sinal, inteiro, centavos = m.groups()
    valor = int(inteiro.replace(".", "")) * 100 + int(centavos)
    return -valor if sinal else valor
