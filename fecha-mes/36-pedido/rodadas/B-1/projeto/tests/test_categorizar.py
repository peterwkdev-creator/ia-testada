import unittest

from fecha_mes import categorizar


class TestCategorizar(unittest.TestCase):
    def test_palavra_chave_define_a_categoria(self):
        casos = {
            "Compra Supermercado Dia": "mercado",
            "padaria da esquina": "mercado",
            "UBER *TRIP": "transporte",
            "Posto Shell combustivel": "transporte",
            "Cinema Shopping": "lazer",
            "NETFLIX.COM": "lazer",
        }
        for descricao, esperado in casos.items():
            with self.subTest(descricao=descricao):
                self.assertEqual(categorizar(descricao), esperado)

    def test_nao_diferencia_maiuscula_nem_acento(self):
        for descricao in ("ônibus", "ÔNIBUS", "Onibus", "metrô"):
            with self.subTest(descricao=descricao):
                self.assertEqual(categorizar(descricao), "transporte")

    def test_sem_palavra_chave_vira_outros(self):
        for descricao in ("salario", "farmacia", "", "   "):
            with self.subTest(descricao=descricao):
                self.assertEqual(categorizar(descricao), "outros")

    def test_palavra_dentro_de_outra_nao_conta(self):
        # "bar" não deve casar com "barbearia"; "posto" não casa com "imposto".
        self.assertEqual(categorizar("Barbearia"), "outros")
        self.assertEqual(categorizar("imposto de renda"), "outros")


if __name__ == "__main__":
    unittest.main()
