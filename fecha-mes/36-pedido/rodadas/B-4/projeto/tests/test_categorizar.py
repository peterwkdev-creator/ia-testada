import unittest

from fecha_mes import categorizar


class TestCategorizar(unittest.TestCase):
    def test_categoria_pela_palavra_chave(self):
        casos = {
            "MERCADO BOM PRECO": "mercado",
            "PADARIA DA ESQUINA": "mercado",
            "UBER *VIAGEM": "transporte",
            "Posto Shell": "transporte",
            "CINEMA SHOPPING": "lazer",
            "netflix.com": "lazer",
        }
        for descricao, esperado in casos.items():
            with self.subTest(descricao=descricao):
                self.assertEqual(categorizar(descricao), esperado)

    def test_nao_diferencia_maiuscula(self):
        for descricao in ("mercado bom preco", "MERCADO BOM PRECO", "Mercado Bom Preco"):
            with self.subTest(descricao=descricao):
                self.assertEqual(categorizar(descricao), "mercado")

    def test_ignora_acento(self):
        self.assertEqual(categorizar("Ônibus Urbano"), "transporte")
        self.assertEqual(categorizar("AÇOUGUE CENTRAL"), "mercado")

    def test_sem_palavra_chave_vira_outros(self):
        for descricao in ("SALARIO EMPRESA FICTICIA", "FARMACIA SAUDE", ""):
            with self.subTest(descricao=descricao):
                self.assertEqual(categorizar(descricao), "outros")

    def test_casa_palavra_inteira_nao_pedaco(self):
        self.assertEqual(categorizar("BARBEARIA DO ZE"), "outros")
        self.assertEqual(categorizar("BAR DO ZE"), "lazer")


if __name__ == "__main__":
    unittest.main()
