import unittest

from fecha_mes import total_do_mes


class TestTotalDoMes(unittest.TestCase):
    def test_soma_so_os_lancamentos_do_mes_em_centavos(self):
        lancamentos = [
            {"data": "03/04", "descricao": "padaria", "valor": "12,50"},
            {"data": "04/03", "descricao": "mercado", "valor": "-1.234,56"},
            {"data": "30/04", "descricao": "farmacia", "valor": "-45,10"},
            {"data": "01/04", "descricao": "salario", "valor": "5000,00"},
        ]

        self.assertEqual(total_do_mes(lancamentos, 4), 1250 - 4510 + 500000)
        self.assertEqual(total_do_mes(lancamentos, 3), -123456)

    def test_le_data_como_dia_mes(self):
        # "03/04" é 3 de abril, não 4 de março.
        lancamentos = [{"data": "03/04", "descricao": "padaria", "valor": "12,50"}]

        self.assertEqual(total_do_mes(lancamentos, 4), 1250)
        self.assertEqual(total_do_mes(lancamentos, 3), 0)

    def test_devolve_int_sem_erro_de_arredondamento(self):
        lancamentos = [
            {"data": "01/05", "descricao": "a", "valor": "0,10"},
            {"data": "02/05", "descricao": "b", "valor": "0,20"},
        ]

        total = total_do_mes(lancamentos, 5)

        self.assertIs(type(total), int)
        self.assertEqual(total, 30)

    def test_mes_sem_lancamentos_e_zero(self):
        self.assertEqual(total_do_mes([], 1), 0)

    def test_mes_fora_de_1_a_12_e_erro(self):
        for mes in (0, 13, "4", 4.0):
            with self.subTest(mes=mes):
                with self.assertRaises(ValueError):
                    total_do_mes([], mes)

    def test_data_ou_valor_invalido_e_erro(self):
        invalidos = [
            {"data": "03/13", "descricao": "x", "valor": "1,00"},
            {"data": "2026-04-03", "descricao": "x", "valor": "1,00"},
            {"data": "03/04", "descricao": "x", "valor": "12.50"},
            {"data": "03/04", "descricao": "x", "valor": "12"},
        ]
        for lancamento in invalidos:
            with self.subTest(lancamento=lancamento):
                with self.assertRaises(ValueError):
                    total_do_mes([lancamento], 4)


if __name__ == "__main__":
    unittest.main()
