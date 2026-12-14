import datetime
import os
import unittest

from fecha_mes import SEM_CATEGORIA, categoria_de, categorizar, ler_extrato

EXEMPLO = os.path.join(
    os.path.dirname(__file__), "..", "dados", "originais", "extrato-exemplo.csv"
)


class TestCategorizar(unittest.TestCase):
    def test_categoriza_o_extrato_de_exemplo(self):
        lancamentos = categorizar(ler_extrato(EXEMPLO))

        self.assertEqual(
            [(l["descricao"], l["categoria"]) for l in lancamentos],
            [
                ("SALARIO EMPRESA FICTICIA", "salario"),
                ("MERCADO BOM PRECO", "mercado"),
                ("FARMACIA SAUDE", "saude"),
                ("UBER *VIAGEM", "transporte"),
                ("ESTORNO UBER *VIAGEM", "transporte"),
                ("MERCADO BOM PRECO", "mercado"),
                ("PADARIA DA ESQUINA", "alimentacao"),
                ("MERCADO BOM PRECO", "mercado"),
            ],
        )

    def test_preserva_os_outros_campos_e_nao_altera_a_entrada(self):
        original = {
            "data": datetime.date(2026, 3, 3),
            "descricao": "MERCADO BOM PRECO",
            "centavos": -51240,
        }
        entrada = [original]

        saida = categorizar(entrada)

        self.assertEqual(saida, [{**original, "categoria": "mercado"}])
        self.assertNotIn("categoria", original)

    def test_sem_regra_que_case_vai_para_outros(self):
        self.assertEqual(categoria_de("PIX JOAO DA SILVA"), SEM_CATEGORIA)
        self.assertEqual(categorizar([]), [])

    def test_ignora_caixa_e_acentos(self):
        self.assertEqual(categoria_de("Farmácia Popular"), "saude")
        self.assertEqual(categoria_de("uber *viagem"), "transporte")
        self.assertEqual(categoria_de("CAFE", [("café", "lazer")]), "lazer")

    def test_primeira_regra_que_casa_vence(self):
        regras = [("UBER EATS", "alimentacao"), ("UBER", "transporte")]

        self.assertEqual(categoria_de("UBER EATS PEDIDO", regras), "alimentacao")
        self.assertEqual(categoria_de("UBER *VIAGEM", regras), "transporte")


if __name__ == "__main__":
    unittest.main()
