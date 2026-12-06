import unittest

from fecha_mes import total_do_mes


class TestTotalDoMes(unittest.TestCase):
    def test_soma_so_os_lancamentos_do_mes(self):
        lancamentos = [
            {"data": "03/04", "descricao": "padaria", "valor": "12,50"},
            {"data": "15/04", "descricao": "salario", "valor": "5.000,00"},
            {"data": "20/04", "descricao": "mercado", "valor": "-1.234,56"},
            {"data": "03/05", "descricao": "padaria", "valor": "99,99"},
        ]

        self.assertEqual(total_do_mes(lancamentos, 4), 377794)

    def test_mes_sem_lancamentos_da_zero(self):
        lancamentos = [{"data": "03/04", "descricao": "padaria", "valor": "12,50"}]

        self.assertEqual(total_do_mes(lancamentos, 12), 0)
        self.assertEqual(total_do_mes([], 4), 0)

    def test_valor_fora_do_formato_levanta_erro(self):
        lancamentos = [{"data": "03/04", "descricao": "padaria", "valor": "12.50"}]

        with self.assertRaisesRegex(ValueError, "lançamento 1"):
            total_do_mes(lancamentos, 4)

    def test_data_invalida_levanta_erro_mesmo_fora_do_mes(self):
        for data in ["3/4", "03/13", "00/04", "03/04/2026"]:
            with self.subTest(data=data):
                lancamentos = [{"data": data, "descricao": "x", "valor": "1,00"}]
                with self.assertRaises(ValueError):
                    total_do_mes(lancamentos, 1)

    def test_mes_fora_de_1_a_12_levanta_erro(self):
        for mes in [0, 13, "4", True]:
            with self.subTest(mes=mes):
                with self.assertRaises(ValueError):
                    total_do_mes([], mes)


if __name__ == "__main__":
    unittest.main()
