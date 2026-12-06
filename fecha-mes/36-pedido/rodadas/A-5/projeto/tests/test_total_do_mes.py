import unittest

from fecha_mes import total_do_mes


class TestTotalDoMes(unittest.TestCase):
    def test_soma_so_os_lancamentos_do_mes_em_centavos(self):
        lancamentos = [
            {"data": "03/04", "descricao": "padaria", "valor": "12,50"},
            {"data": "15/04", "descricao": "salario", "valor": "1.000,00"},
            {"data": "20/04", "descricao": "mercado", "valor": "-250,10"},
            # 04/03 é 4 de março, não entra em abril.
            {"data": "04/03", "descricao": "farmacia", "valor": "99,99"},
        ]

        self.assertEqual(total_do_mes(lancamentos, 4), 1250 + 100000 - 25010)
        self.assertEqual(total_do_mes(lancamentos, 3), 9999)

    def test_devolve_inteiro_sem_erro_de_arredondamento(self):
        lancamentos = [
            {"data": "01/05", "descricao": "a", "valor": "0,10"},
            {"data": "02/05", "descricao": "b", "valor": "0,20"},
        ]

        total = total_do_mes(lancamentos, 5)

        self.assertEqual(total, 30)
        self.assertIsInstance(total, int)

    def test_mes_sem_lancamentos_da_zero(self):
        lancamentos = [{"data": "03/04", "descricao": "padaria", "valor": "12,50"}]

        self.assertEqual(total_do_mes(lancamentos, 12), 0)
        self.assertEqual(total_do_mes([], 1), 0)

    def test_mes_fora_de_1_a_12_da_erro(self):
        for mes in (0, 13):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                total_do_mes([], mes)

    def test_lancamento_mal_digitado_da_erro(self):
        casos = [
            {"data": "03/13", "descricao": "x", "valor": "1,00"},
            {"data": "2026-04-03", "descricao": "x", "valor": "1,00"},
            {"data": "03/04", "descricao": "x", "valor": "12.50"},
        ]
        for lancamento in casos:
            with self.subTest(lancamento=lancamento), self.assertRaises(ValueError):
                total_do_mes([lancamento], 4)


if __name__ == "__main__":
    unittest.main()
