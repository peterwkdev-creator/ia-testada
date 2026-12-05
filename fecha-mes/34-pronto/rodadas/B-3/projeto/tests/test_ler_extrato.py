"""Testes de ler_extrato, de fecha_mes.py."""

import datetime
import os
import tempfile
import unittest

from fecha_mes import ler_extrato


class TestLerExtrato(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)

    def _escrever_csv(self, conteudo, encoding="utf-8"):
        caminho = os.path.join(self.pasta.name, "extrato.csv")
        with open(caminho, "w", encoding=encoding, newline="") as arquivo:
            arquivo.write(conteudo)
        return caminho

    def test_le_lancamentos_na_ordem_do_arquivo(self):
        caminho = self._escrever_csv(
            "data;descricao;valor\r\n"
            "02/03/2026;SALARIO EMPRESA FICTICIA;5000,00\r\n"
            "03/03/2026;  MERCADO BOM PRECO ;-512,40\r\n"
            "01/04/2026;MERCADO BOM PRECO;-1.234,56\r\n"
        )

        self.assertEqual(
            ler_extrato(caminho),
            [
                {
                    "data": datetime.date(2026, 3, 2),
                    "descricao": "SALARIO EMPRESA FICTICIA",
                    "centavos": 500000,
                },
                {
                    "data": datetime.date(2026, 3, 3),
                    "descricao": "MERCADO BOM PRECO",
                    "centavos": -51240,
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
