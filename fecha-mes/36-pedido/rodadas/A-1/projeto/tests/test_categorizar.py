import datetime
import unittest

from fecha_mes import SEM_CATEGORIA, categoria_de, categorizar


class TestCategorizar(unittest.TestCase):
    def test_categoriza_lancamentos_do_extrato_exemplo(self):
        casos = {
            "SALARIO EMPRESA FICTICIA": "renda",
            "MERCADO BOM PRECO": "mercado",
            "FARMACIA SAUDE": "saúde",
            "UBER *VIAGEM": "transporte",
            "ESTORNO UBER *VIAGEM": "transporte",
            "PADARIA DA ESQUINA": "alimentação",
        }
        for descricao, esperada in casos.items():
            with self.subTest(descricao=descricao):
                self.assertEqual(categoria_de(descricao), esperada)

    def test_ignora_maiusculas_e_acentos(self):
        self.assertEqual(categoria_de("Farmácia Popular"), "saúde")
        self.assertEqual(categoria_de("salário"), "renda")

    def test_sem_regra_cai_em_outros(self):
        self.assertEqual(categoria_de("LOJA DESCONHECIDA"), SEM_CATEGORIA)

    def test_primeira_regra_que_casa_vence(self):
        regras = [("uber", "transporte"), ("eats", "alimentação")]
        self.assertEqual(categoria_de("UBER EATS", regras), "transporte")

    def test_devolve_copias_com_categoria_sem_alterar_entrada(self):
        original = {
            "data": datetime.date(2026, 3, 3),
            "descricao": "MERCADO BOM PRECO",
            "centavos": -51240,
        }
        lancamentos = [original]

        resultado = categorizar(lancamentos)

        self.assertEqual(resultado, [{**original, "categoria": "mercado"}])
        self.assertNotIn("categoria", original)
        self.assertEqual(categorizar([]), [])


if __name__ == "__main__":
    unittest.main()
