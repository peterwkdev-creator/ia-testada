"""Testes de ler_extrato."""

import datetime
import os
import tempfile
import unittest

from fecha_mes import ler_extrato


class TestLerExtrato(unittest.TestCase):
    def test_le_lancamentos_na_ordem_do_arquivo(self):
        conteudo = (
            "data;descricao;valor\n"
            "01/03/2026;Salário;5.000,00\n"
            "02/03/2026;  Mercado  ;-1.234,56\n"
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
                    "data": datetime.date(2026, 3, 1),
                    "descricao": "Salário",
                    "centavos": 500000,
                },
                {
                    "data": datetime.date(2026, 3, 2),
                    "descricao": "Mercado",
                    "centavos": -123456,
                },
            ],
        )


if __name__ == "__main__":
    unittest.main()
