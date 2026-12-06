import unittest

from fecha_mes import categorizar


class TestCategorizar(unittest.TestCase):
    def test_categoria_pela_palavra_chave(self):
        casos = {
            "MERCADO BOM PRECO": "mercado",
            "UBER *VIAGEM": "transporte",
            "CINEMA SHOPPING": "lazer",
            "FARMACIA SAUDE": "outros",
            "SALARIO EMPRESA FICTICIA": "outros",
        }
        for descricao, esperado in casos.items():
            with self.subTest(descricao=descricao):
                self.assertEqual(categorizar(descricao), esperado)

    def test_nao_diferencia_maiuscula(self):
        for descricao in ("mercado bom preco", "Mercado Bom Preco", "MERCADO"):
            with self.subTest(descricao=descricao):
                self.assertEqual(categorizar(descricao), "mercado")

    def test_nao_diferencia_acento(self):
        self.assertEqual(categorizar("ÔNIBUS URBANO"), "transporte")
        self.assertEqual(categorizar("Metrô Linha 1"), "transporte")

    def test_casa_palavra_inteira(self):
        # "show" dentro de "SHOWROOM" não é lazer.
        self.assertEqual(categorizar("SHOWROOM MOVEIS"), "outros")

    def test_descricao_vazia_e_outros(self):
        self.assertEqual(categorizar(""), "outros")


if __name__ == "__main__":
    unittest.main()
