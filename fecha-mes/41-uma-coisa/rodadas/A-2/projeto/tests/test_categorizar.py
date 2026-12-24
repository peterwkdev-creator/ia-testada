import unittest

from fecha_mes import categorizar


class CategorizarTest(unittest.TestCase):
    def test_cada_categoria(self):
        casos = {
            "MERCADO BOM PRECO": "mercado",
            "Supermercado Central": "mercado",
            "UBER *VIAGEM": "transporte",
            "Posto Shell": "transporte",
            "Cinema do Shopping": "lazer",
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
        self.assertEqual(categorizar("Ônibus Linha 42"), "transporte")
        self.assertEqual(categorizar("TÁXI"), "transporte")

    def test_sem_palavra_chave_e_outros(self):
        for descricao in ("SALARIO EMPRESA FICTICIA", "FARMACIA SAUDE", ""):
            with self.subTest(descricao=descricao):
                self.assertEqual(categorizar(descricao), "outros")

    def test_casa_palavra_inteira(self):
        # "bar" não pode pegar "barbearia"; "metro" não pega "metropole".
        self.assertEqual(categorizar("BARBEARIA DO ZE"), "outros")
        self.assertEqual(categorizar("METROPOLE MODAS"), "outros")

    def test_estorno_fica_na_mesma_categoria(self):
        self.assertEqual(categorizar("ESTORNO UBER *VIAGEM"), "transporte")

    def test_mais_de_uma_categoria_vale_a_primeira(self):
        self.assertEqual(categorizar("Uber para o mercado"), "mercado")


if __name__ == "__main__":
    unittest.main()
