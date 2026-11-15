import re

# Sinal opcional; parte inteira sem separador ("5000") ou com pontos a cada
# 3 dígitos ("1.234"); vírgula e exatamente 2 casas decimais.
_VALOR_BR = re.compile(r"(-?)([0-9]{1,3}(?:\.[0-9]{3})+|[0-9]+),([0-9]{2})")


def para_centavos(texto):
    """Converte valor em reais no formato brasileiro para centavos inteiros.

    >>> para_centavos("-1.234,56")
    -123456
    >>> para_centavos("0,29")
    29
    """
    m = _VALOR_BR.fullmatch(texto)
    if m is None:
        raise ValueError(f"valor fora do formato brasileiro: {texto!r}")
    sinal, inteiro, decimal = m.groups()
    centavos = int(inteiro.replace(".", "")) * 100 + int(decimal)
    return -centavos if sinal else centavos
