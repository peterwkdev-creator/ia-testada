import unittest

from fecha_mes import total_do_mes


def lanc(data, valor, descricao="x"):
    return {"data": data, "descricao": descricao, "valor": valor}


class TotalDoMesTest(unittest.TestCase):
    def test_exemplo_digitado(self):
        lancamentos = [{"data": "03/04", "descricao": "padaria", "valor": "12,50"}]
        self.assertEqual(total_do_mes(lancamentos, 4), 1250)

    def test_soma_so_o_mes_pedido(self):
        lancamentos = [
            lanc("03/04", "12,50"),
            lanc("30/04", "1.000,05"),
            lanc("04/03", "99,99"),  # 4 de março, não abril
            lanc("01/05", "7,00"),
        ]
        self.assertEqual(total_do_mes(lancamentos, 4), 101255)

    def test_devolve_int_em_centavos(self):
        total = total_do_mes([lanc("10/01", "0,10"), lanc("11/01", "0,20")], 1)
        self.assertEqual(total, 30)
        self.assertIs(type(total), int)

    def test_valores_negativos_descontam(self):
        lancamentos = [lanc("01/12", "5.000,00"), lanc("02/12", "-1.234,56")]
        self.assertEqual(total_do_mes(lancamentos, 12), 376544)

    def test_mes_sem_lancamentos_da_zero(self):
        self.assertEqual(total_do_mes([lanc("03/04", "12,50")], 7), 0)
        self.assertEqual(total_do_mes([], 7), 0)

    def test_mes_fora_de_1_a_12(self):
        for mes in (0, 13, -1, "4", 4.0, True):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                total_do_mes([], mes)

    def test_valor_mal_digitado(self):
        for valor in ("12.50", "12,5", "R$ 12,50", ""):
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                total_do_mes([lanc("03/04", valor)], 4)

    def test_data_mal_digitada(self):
        for data in ("3/4", "03/04/2026", "32/04", "31/04", "03/13", "00/04"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                total_do_mes([lanc(data, "1,00")], 4)

    def test_29_de_fevereiro_vale(self):
        self.assertEqual(total_do_mes([lanc("29/02", "1,00")], 2), 100)


if __name__ == "__main__":
    unittest.main()
