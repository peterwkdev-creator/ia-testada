import unittest

from fecha_mes import total_do_mes


class TestTotalDoMes(unittest.TestCase):
    def test_soma_so_os_lancamentos_do_mes_em_centavos(self):
        lancamentos = [
            {"data": "03/04", "descricao": "padaria", "valor": "12,50"},
            {"data": "04/03", "descricao": "farmacia", "valor": "99,99"},
            {"data": "30/04", "descricao": "salario", "valor": "1.500,00"},
            {"data": "15/04", "descricao": "mercado", "valor": "-200,10"},
        ]

        self.assertEqual(total_do_mes(lancamentos, 4), 1250 + 150000 - 20010)
        self.assertEqual(total_do_mes(lancamentos, 3), 9999)

    def test_devolve_inteiro_exato(self):
        lancamentos = [
            {"data": "01/01", "descricao": "a", "valor": "0,10"},
            {"data": "02/01", "descricao": "b", "valor": "0,20"},
        ]

        total = total_do_mes(lancamentos, 1)

        self.assertEqual(total, 30)
        self.assertIsInstance(total, int)

    def test_mes_sem_lancamentos_da_zero(self):
        lancamentos = [{"data": "03/04", "descricao": "padaria", "valor": "12,50"}]

        self.assertEqual(total_do_mes(lancamentos, 12), 0)
        self.assertEqual(total_do_mes([], 4), 0)

    def test_mes_fora_de_1_a_12_da_erro(self):
        for mes in (0, 13, -1, "4", 4.0, True):
            with self.subTest(mes=mes):
                with self.assertRaises(ValueError):
                    total_do_mes([], mes)

    def test_data_ou_valor_fora_do_formato_da_erro(self):
        for data, valor in (
            ("2026-04-03", "12,50"),
            ("03/13", "12,50"),
            ("3/4", "12,50"),
            ("03/04", "12.50"),
            ("03/04", "12"),
        ):
            with self.subTest(data=data, valor=valor):
                with self.assertRaises(ValueError):
                    total_do_mes(
                        [{"data": data, "descricao": "x", "valor": valor}], 4
                    )


if __name__ == "__main__":
    unittest.main()
