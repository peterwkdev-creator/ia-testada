import datetime
import os
import unittest

from fecha_mes import categoria_de, categorizar, ler_extrato

EXEMPLO = os.path.join(
    os.path.dirname(__file__), "..", "dados", "originais", "extrato-exemplo.csv"
)


class TestCategoriaDe(unittest.TestCase):
    def test_regras_padrao(self):
        casos = {
            "SALARIO EMPRESA FICTICIA": "renda",
            "MERCADO BOM PRECO": "mercado",
            "FARMACIA SAUDE": "saúde",
            "UBER *VIAGEM": "transporte",
            "PADARIA DA ESQUINA": "alimentação",
        }
        for descricao, esperada in casos.items():
            with self.subTest(descricao=descricao):
                self.assertEqual(categoria_de(descricao), esperada)

    def test_estorno_fica_na_categoria_do_gasto(self):
        self.assertEqual(categoria_de("ESTORNO UBER *VIAGEM"), "transporte")

    def test_ignora_maiusculas(self):
        self.assertEqual(categoria_de("padaria da esquina"), "alimentação")

    def test_sem_regra_vira_outros(self):
        self.assertEqual(categoria_de("PIX JOAO"), "outros")

    def test_regras_proprias_primeira_que_casa_vence(self):
        regras = (("POSTO", "carro"), ("POSTO SAUDE", "saúde"))
        self.assertEqual(categoria_de("POSTO SAUDE CENTRO", regras), "carro")


class TestCategorizar(unittest.TestCase):
    def test_acrescenta_categoria_sem_alterar_originais(self):
        original = {
            "data": datetime.date(2026, 3, 3),
            "descricao": "MERCADO BOM PRECO",
            "centavos": -51240,
        }

        resultado = categorizar([original])

        self.assertEqual(resultado, [{**original, "categoria": "mercado"}])
        self.assertNotIn("categoria", original)

    def test_extrato_de_exemplo(self):
        categorias = [l["categoria"] for l in categorizar(ler_extrato(EXEMPLO))]

        self.assertEqual(
            categorias,
            [
                "renda",
                "mercado",
                "saúde",
                "transporte",
                "transporte",
                "mercado",
                "alimentação",
                "mercado",
            ],
        )


if __name__ == "__main__":
    unittest.main()
