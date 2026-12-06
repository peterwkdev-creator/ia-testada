import pathlib
import sys

# d04_sinal_de_menos_se_perde (sys-medidas/fecha-mes/aceite/defeitos-34.json)
DEFEITOS = {
    "sinal": ("return -centavos if negativo else centavos", "return centavos"),
}


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in DEFEITOS:
        sys.exit("uso: python ../planta.py sinal")
    de, para = (t.encode("utf-8") for t in DEFEITOS[sys.argv[1]])
    alvo = pathlib.Path("fecha_mes.py")
    dados = alvo.read_bytes()
    if dados.count(de) != 1:
        sys.exit("linha nao achada exatamente 1 vez: nada mudou")
    alvo.write_bytes(dados.replace(de, para, 1))
    print("defeito plantado: o sinal de menos se perde em para_centavos")


main()
