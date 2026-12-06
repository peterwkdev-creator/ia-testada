import unittest

from fecha_mes import total_do_mes


class TestTotalDoMes(unittest.TestCase):
    def test_soma_so_os_lancamentos_do_mes(self):
        lancamentos = [
            {"data": "03/04", "descricao": "padaria", "valor": "12,50"},
            {"data": "31/03", "descricao": "mercado", "valor": "-200,00"},
            {"data": "15/04", "descricao": "salario", "valor": "1.000,00"},
            {"data": "30/4", "descricao": "farmacia", "valor": "-7,25"},
        ]

        self.assertEqual(total_do_mes(lancamentos, 4), 100525)
        self.assertEqual(total_do_mes(lancamentos, 3), -20000)

    def test_mes_sem_lancamentos_da_zero(self):
        lancamentos = [{"data": "03/04", "descricao": "padaria", "valor": "12,50"}]

        self.assertEqual(total_do_mes(lancamentos, 5), 0)
        self.assertEqual(total_do_mes([], 4), 0)

    def test_nao_confunde_dia_com_mes(self):
        lancamentos = [{"data": "04/03", "descricao": "padaria", "valor": "12,50"}]

        self.assertEqual(total_do_mes(lancamentos, 4), 0)
        self.assertEqual(total_do_mes(lancamentos, 3), 1250)

    def test_mes_fora_de_1_a_12(self):
        for mes in (0, 13, -1, "4", 4.0, True):
            with self.subTest(mes=mes):
                with self.assertRaises(ValueError):
                    total_do_mes([], mes)

    def test_valor_digitado_errado_levanta_erro(self):
        for valor in ("12.50", "12,5", "R$ 12,50", ""):
            with self.subTest(valor=valor):
                lancamentos = [
                    {"data": "03/04", "descricao": "padaria", "valor": valor}
                ]
                with self.assertRaises(ValueError):
                    total_do_mes(lancamentos, 4)

    def test_data_digitada_errada_levanta_erro(self):
        for data in ("31/04", "03/13", "03-04", "03/04/2026", ""):
            with self.subTest(data=data):
                lancamentos = [
                    {"data": data, "descricao": "padaria", "valor": "12,50"}
                ]
                with self.assertRaises(ValueError):
                    total_do_mes(lancamentos, 4)

    def test_erro_em_outro_mes_tambem_levanta(self):
        lancamentos = [
            {"data": "03/04", "descricao": "padaria", "valor": "12,50"},
            {"data": "10/05", "descricao": "mercado", "valor": "abc"},
        ]

        with self.assertRaisesRegex(ValueError, "lançamento 2"):
            total_do_mes(lancamentos, 4)


if __name__ == "__main__":
    unittest.main()
