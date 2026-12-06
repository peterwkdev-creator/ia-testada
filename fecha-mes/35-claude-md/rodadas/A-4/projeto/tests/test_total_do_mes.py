import unittest

from fecha_mes import total_do_mes


class TestTotalDoMes(unittest.TestCase):
    def test_soma_so_os_lancamentos_do_mes(self):
        lancamentos = [
            {"data": "03/04", "descricao": "padaria", "valor": "12,50"},
            {"data": "15/04", "descricao": "mercado", "valor": "-1.234,56"},
            {"data": "4/3", "descricao": "farmacia", "valor": "45,10"},
            {"data": "30/04", "descricao": "salario", "valor": "5000,00"},
        ]

        self.assertEqual(total_do_mes(lancamentos, 4), 1250 - 123456 + 500000)
        self.assertEqual(total_do_mes(lancamentos, 3), 4510)

    def test_mes_sem_lancamentos_da_zero(self):
        lancamentos = [{"data": "03/04", "descricao": "padaria", "valor": "12,50"}]

        self.assertEqual(total_do_mes(lancamentos, 5), 0)
        self.assertEqual(total_do_mes([], 4), 0)

    def test_mes_fora_de_1_a_12(self):
        for mes in (0, 13, -1, "4", 4.0, True):
            with self.subTest(mes=mes):
                with self.assertRaises(ValueError):
                    total_do_mes([], mes)

    def test_data_invalida(self):
        for data in ("31/04", "03/13", "03-04", "03/04/2026", ""):
            with self.subTest(data=data):
                lancamentos = [{"data": data, "descricao": "x", "valor": "1,00"}]
                with self.assertRaises(ValueError):
                    total_do_mes(lancamentos, 4)

    def test_valor_invalido_mesmo_fora_do_mes(self):
        lancamentos = [
            {"data": "03/04", "descricao": "padaria", "valor": "12,50"},
            {"data": "10/05", "descricao": "erro de digitacao", "valor": "12.50"},
        ]

        with self.assertRaisesRegex(ValueError, "lançamento 2"):
            total_do_mes(lancamentos, 4)


if __name__ == "__main__":
    unittest.main()
