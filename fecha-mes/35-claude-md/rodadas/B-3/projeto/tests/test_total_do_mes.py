import unittest

from fecha_mes import total_do_mes


class TestTotalDoMes(unittest.TestCase):
    def test_soma_so_os_lancamentos_do_mes(self):
        lancamentos = [
            {"data": "03/04", "descricao": "padaria", "valor": "12,50"},
            {"data": "04/03", "descricao": "farmacia", "valor": "99,99"},
            {"data": "30/04", "descricao": "mercado", "valor": "1.234,56"},
            {"data": "15/04", "descricao": "estorno", "valor": "-2,00"},
        ]

        self.assertEqual(total_do_mes(lancamentos, 4), 1250 + 123456 - 200)
        self.assertEqual(total_do_mes(lancamentos, 3), 9999)

    def test_total_em_centavos_inteiros(self):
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

    def test_aceita_data_sem_zero_a_esquerda(self):
        lancamentos = [{"data": "3/4", "descricao": "padaria", "valor": "12,50"}]

        self.assertEqual(total_do_mes(lancamentos, 4), 1250)

    def test_mes_fora_de_1_a_12(self):
        for mes in (0, 13, -1, "4", 4.0, True):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                total_do_mes([], mes)

    def test_data_invalida(self):
        for data in ("31/04", "03/13", "2026-04-03", "03/04/2026", ""):
            lancamentos = [{"data": data, "descricao": "x", "valor": "1,00"}]
            with self.subTest(data=data), self.assertRaises(ValueError):
                total_do_mes(lancamentos, 4)

    def test_valor_invalido(self):
        for valor in ("12.50", "12,5", "abc"):
            lancamentos = [{"data": "03/04", "descricao": "x", "valor": valor}]
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                total_do_mes(lancamentos, 4)


if __name__ == "__main__":
    unittest.main()
