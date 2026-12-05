import datetime
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fecha_mes import ler_extrato


class TestLerExtrato(unittest.TestCase):
    def test_le_lancamentos_na_ordem_do_arquivo(self):
        conteudo = (
            "data;descricao;valor\n"
            "02/03/2026;SALARIO EMPRESA FICTICIA;5000,00\n"
            "01/04/2026;MERCADO BOM PRECO;-1.234,56\n"
        )
        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, "extrato.csv")
            with open(caminho, "w", encoding="utf-8", newline="") as arquivo:
                arquivo.write(conteudo)

            lancamentos = ler_extrato(caminho)

        self.assertEqual(
            lancamentos,
            [
                {
                    "data": datetime.date(2026, 3, 2),
                    "descricao": "SALARIO EMPRESA FICTICIA",
                    "centavos": 500000,
                },
                {
                    "data": datetime.date(2026, 4, 1),
                    "descricao": "MERCADO BOM PRECO",
                    "centavos": -123456,
                },
            ],
        )


if __name__ == "__main__":
    unittest.main()
