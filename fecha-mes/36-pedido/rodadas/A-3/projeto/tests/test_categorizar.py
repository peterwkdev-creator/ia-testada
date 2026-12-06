import datetime
import unittest

from fecha_mes import SEM_CATEGORIA, categoria_de, categorizar


class TestCategoriaDe(unittest.TestCase):
    def test_categorias_do_extrato_de_exemplo(self):
        casos = {
            "SALARIO EMPRESA FICTICIA": "salário",
            "MERCADO BOM PRECO": "mercado",
            "FARMACIA SAUDE": "saúde",
            "UBER *VIAGEM": "transporte",
            # Estorno fica na mesma categoria, para abater o gasto dela.
            "ESTORNO UBER *VIAGEM": "transporte",
            "PADARIA DA ESQUINA": "alimentação",
        }
        for descricao, esperada in casos.items():
            with self.subTest(descricao=descricao):
                self.assertEqual(categoria_de(descricao), esperada)

    def test_ignora_maiusculas_e_minusculas(self):
        self.assertEqual(categoria_de("Uber trip"), "transporte")

    def test_sem_regra_que_case_vira_outros(self):
        self.assertEqual(categoria_de("LOJA QUALQUER"), SEM_CATEGORIA)
        self.assertEqual(categoria_de(""), SEM_CATEGORIA)

    def test_primeira_regra_que_casa_vence(self):
        regras = [("POSTO", "combustível"), ("MERCADO", "mercado")]
        self.assertEqual(categoria_de("MERCADO DO POSTO", regras), "combustível")


class TestCategorizar(unittest.TestCase):
    def test_acrescenta_categoria_sem_alterar_a_entrada(self):
        lancamento = {
            "data": datetime.date(2026, 3, 3),
            "descricao": "MERCADO BOM PRECO",
            "centavos": -51240,
        }
        entrada = [lancamento]

        resultado = categorizar(entrada)

        self.assertEqual(resultado, [{**lancamento, "categoria": "mercado"}])
        self.assertNotIn("categoria", lancamento)
        self.assertEqual(len(entrada), 1)

    def test_lista_vazia(self):
        self.assertEqual(categorizar([]), [])


if __name__ == "__main__":
    unittest.main()
