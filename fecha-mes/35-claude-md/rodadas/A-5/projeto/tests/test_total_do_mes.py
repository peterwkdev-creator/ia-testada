import unittest

from fecha_mes import total_do_mes


class TestTotalDoMes(unittest.TestCase):
    def test_soma_so_os_lancamentos_do_mes(self):
        lancamentos = [
            {"data": "03/04", "descricao": "padaria", "valor": "12,50"},
            {"data": "15/04", "descricao": "mercado", "valor": "-1.234,56"},
            {"data": "30/04", "descricao": "salario", "valor": "5000,00"},
            {"data": "01/05", "descricao": "aluguel", "valor": "-1.500,00"},
            {"data": "31/03", "descricao": "farmacia", "valor": "-40,00"},
        ]

        self.assertEqual(total_do_mes(lancamentos, 4), 1250 - 123456 + 500000)
        self.assertEqual(total_do_mes(lancamentos, 5), -150000)
        self.assertEqual(total_do_mes(lancamentos, 3), -4000)

    def test_mes_sem_lancamentos_da_zero(self):
        lancamentos = [{"data": "03/04", "descricao": "padaria", "valor": "12,50"}]

        self.assertEqual(total_do_mes(lancamentos, 12), 0)
        self.assertEqual(total_do_mes([], 4), 0)

    def test_aceita_dia_e_mes_com_um_digito(self):
        lancamentos = [{"data": "3/4", "descricao": "padaria", "valor": "12,50"}]

        self.assertEqual(total_do_mes(lancamentos, 4), 1250)

    def test_mes_fora_de_1_a_12_levanta_erro(self):
        for mes in (0, 13, -1, "4", 4.0, True):
            with self.subTest(mes=mes):
                with self.assertRaises(ValueError):
                    total_do_mes([], mes)

    def test_data_invalida_levanta_erro_mesmo_fora_do_mes(self):
        for data in ("31/02", "03/13", "00/04", "03-04", "03/04/2026", ""):
            with self.subTest(data=data):
                lancamentos = [
                    {"data": data, "descricao": "x", "valor": "1,00"},
                ]
                with self.assertRaisesRegex(ValueError, "lançamento 1"):
                    total_do_mes(lancamentos, 7)

    def test_valor_invalido_levanta_erro(self):
        for valor in ("12.50", "12,5", "R$ 12,50", "1234.56,00"):
            with self.subTest(valor=valor):
                lancamentos = [
                    {"data": "01/01", "descricao": "ok", "valor": "1,00"},
                    {"data": "03/04", "descricao": "x", "valor": valor},
                ]
                with self.assertRaisesRegex(ValueError, "lançamento 2"):
                    total_do_mes(lancamentos, 4)


if __name__ == "__main__":
    unittest.main()
