import unittest

from fecha_mes import total_do_mes


class TestTotalDoMes(unittest.TestCase):
    def test_soma_so_os_lancamentos_do_mes(self):
        lancamentos = [
            {"data": "03/04", "descricao": "padaria", "valor": "12,50"},
            {"data": "04/03", "descricao": "mercado", "valor": "-1.234,56"},
            {"data": "30/04", "descricao": "farmacia", "valor": "-45,10"},
            {"data": "15/04", "descricao": "pix recebido", "valor": "100,00"},
        ]

        self.assertEqual(total_do_mes(lancamentos, 4), 1250 - 4510 + 10000)
        self.assertEqual(total_do_mes(lancamentos, 3), -123456)

    def test_le_a_data_como_dia_barra_mes(self):
        lancamentos = [{"data": "03/04", "descricao": "padaria", "valor": "12,50"}]

        self.assertEqual(total_do_mes(lancamentos, 4), 1250)
        self.assertEqual(total_do_mes(lancamentos, 3), 0)

    def test_devolve_centavos_inteiros(self):
        lancamentos = [
            {"data": "01/05", "descricao": "a", "valor": "0,10"},
            {"data": "02/05", "descricao": "b", "valor": "0,20"},
        ]

        total = total_do_mes(lancamentos, 5)

        self.assertEqual(total, 30)
        self.assertIs(type(total), int)

    def test_mes_sem_lancamentos_da_zero(self):
        self.assertEqual(total_do_mes([], 1), 0)

    def test_mes_fora_de_1_a_12_e_erro(self):
        for mes in (0, 13, -1, "4", 4.0, True):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                total_do_mes([], mes)

    def test_data_invalida_e_erro(self):
        for data in ("31/04", "03/13", "03-04", "03/04/2026", ""):
            lancamentos = [{"data": data, "descricao": "x", "valor": "1,00"}]
            with self.subTest(data=data), self.assertRaises(ValueError):
                total_do_mes(lancamentos, 4)

    def test_valor_fora_do_formato_e_erro(self):
        for valor in ("12.50", "12", "12,5", "abc"):
            lancamentos = [{"data": "03/04", "descricao": "x", "valor": valor}]
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                total_do_mes(lancamentos, 4)


if __name__ == "__main__":
    unittest.main()
