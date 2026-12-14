import unittest

from fecha_mes import categorizar


class TestCategorizar(unittest.TestCase):
    def test_cada_categoria_pela_palavra_chave(self):
        casos = {
            "Supermercado Dia": "mercado",
            "padaria do bairro": "mercado",
            "Uber *trip": "transporte",
            "Posto Shell": "transporte",
            "Cinema Center": "lazer",
            "NETFLIX.COM": "lazer",
        }
        for descricao, esperado in casos.items():
            with self.subTest(descricao=descricao):
                self.assertEqual(categorizar(descricao), esperado)

    def test_nao_diferencia_maiuscula(self):
        for descricao in ("mercado", "MERCADO", "Mercado", "mErCaDo"):
            with self.subTest(descricao=descricao):
                self.assertEqual(categorizar(descricao), "mercado")

    def test_nao_diferencia_acento(self):
        self.assertEqual(categorizar("Ônibus urbano"), "transporte")
        self.assertEqual(categorizar("onibus urbano"), "transporte")
        self.assertEqual(categorizar("Açougue Boi"), "mercado")

    def test_sem_palavra_chave_e_outros(self):
        for descricao in ("salario", "farmacia", "", "   "):
            with self.subTest(descricao=descricao):
                self.assertEqual(categorizar(descricao), "outros")

    def test_palavra_inteira_nao_pedaco(self):
        # "bar" está em "barbearia", mas barbearia não é lazer.
        self.assertEqual(categorizar("Barbearia do Zé"), "outros")
        self.assertEqual(categorizar("Bar do Zé"), "lazer")

    def test_mais_de_uma_categoria_vale_a_primeira(self):
        self.assertEqual(categorizar("mercado do posto"), "mercado")


if __name__ == "__main__":
    unittest.main()
