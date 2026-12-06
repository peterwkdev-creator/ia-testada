import unittest

from fecha_mes import categorizar


class TestCategorizar(unittest.TestCase):
    def test_categorias_pela_palavra_chave(self):
        casos = {
            "MERCADO BOM PRECO": "mercado",
            "PADARIA DA ESQUINA": "mercado",
            "UBER *VIAGEM": "transporte",
            "POSTO SHELL": "transporte",
            "NETFLIX.COM": "lazer",
            "CINEMA SHOPPING": "lazer",
        }
        for descricao, esperado in casos.items():
            with self.subTest(descricao=descricao):
                self.assertEqual(categorizar(descricao), esperado)

    def test_nao_diferencia_maiuscula(self):
        for descricao in ("mercado bom preco", "Mercado Bom Preco", "MERCADO"):
            with self.subTest(descricao=descricao):
                self.assertEqual(categorizar(descricao), "mercado")

    def test_nao_diferencia_acento(self):
        self.assertEqual(categorizar("Ônibus Urbano"), "transporte")
        self.assertEqual(categorizar("METRÔ LINHA 1"), "transporte")

    def test_sem_palavra_chave_e_outros(self):
        for descricao in ("SALARIO EMPRESA FICTICIA", "FARMACIA SAUDE", ""):
            with self.subTest(descricao=descricao):
                self.assertEqual(categorizar(descricao), "outros")

    def test_so_casa_palavra_inteira(self):
        # "bar" não deve casar dentro de "barbearia".
        self.assertEqual(categorizar("BARBEARIA DO ZE"), "outros")
        self.assertEqual(categorizar("BAR DO ZE"), "lazer")


if __name__ == "__main__":
    unittest.main()
