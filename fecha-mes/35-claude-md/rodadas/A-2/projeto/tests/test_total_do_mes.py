import unittest

from fecha_mes import total_do_mes


class TestTotalDoMes(unittest.TestCase):
    def test_soma_so_os_lancamentos_do_mes(self):
        lancamentos = [
            {"data": "03/04", "descricao": "padaria", "valor": "12,50"},
            {"data": "28/03", "descricao": "mercado", "valor": "300,00"},
            {"data": "15/04", "descricao": "aluguel", "valor": "1.500,00"},
            {"data": "20/04", "descricao": "estorno", "valor": "-2,25"},
        ]

        self.assertEqual(total_do_mes(lancamentos, 4), 151025)
        self.assertEqual(total_do_mes(lancamentos, 3), 30000)

    def test_mes_sem_lancamentos_da_zero(self):
        lancamentos = [{"data": "03/04", "descricao": "padaria", "valor": "12,50"}]

        self.assertEqual(total_do_mes(lancamentos, 5), 0)
        self.assertEqual(total_do_mes([], 4), 0)

    def test_aceita_dia_e_mes_sem_zero_a_esquerda(self):
        lancamentos = [{"data": "3/4", "descricao": "padaria", "valor": "12,50"}]

        self.assertEqual(total_do_mes(lancamentos, 4), 1250)

    def test_mes_fora_de_1_a_12(self):
        for mes in (0, 13, "4", True):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                total_do_mes([], mes)

    def test_valor_digitado_errado_aponta_o_lancamento(self):
        lancamentos = [
            {"data": "03/04", "descricao": "padaria", "valor": "12,50"},
            {"data": "04/04", "descricao": "cafe", "valor": "7.50"},
        ]

        with self.assertRaisesRegex(ValueError, "lançamento 2"):
            total_do_mes(lancamentos, 4)

    def test_data_invalida(self):
        for data in ("31/04", "03/13", "03-04", "03/04/2026"):
            lancamentos = [{"data": data, "descricao": "x", "valor": "1,00"}]
            with self.subTest(data=data), self.assertRaises(ValueError):
                total_do_mes(lancamentos, 4)


if __name__ == "__main__":
    unittest.main()
