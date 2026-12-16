import unittest

from fecha_mes import fechar_mes, total_do_mes


def lanc(data, valor, descricao):
    return {"data": data, "descricao": descricao, "valor": valor}


class FecharMesTest(unittest.TestCase):
    def setUp(self):
        self.lancamentos = [
            lanc("02/03", "5.000,00", "SALARIO EMPRESA FICTICIA"),
            lanc("03/03", "-512,40", "MERCADO BOM PRECO"),
            lanc("05/03", "-12,50", "Padaria Pão Quente"),
            lanc("07/03", "-23,90", "UBER *VIAGEM"),
            lanc("08/03", "23,90", "ESTORNO UBER *VIAGEM"),
            lanc("10/03", "-45,00", "Cinema do Shopping"),
            lanc("12/03", "-89,90", "FARMACIA SAUDE"),
            lanc("25/02", "-210,40", "MERCADO BOM PRECO"),  # fevereiro
            lanc("03/04", "-99,99", "Ônibus"),  # 3 de abril
        ]

    def test_agrupa_por_categoria_em_centavos(self):
        self.assertEqual(
            fechar_mes(self.lancamentos, 3),
            {
                "outros": 500000 - 8990,
                "mercado": -51240 - 1250,
                "transporte": 0,  # estorno zera
                "lazer": -4500,
            },
        )

    def test_totais_sao_int(self):
        for total in fechar_mes(self.lancamentos, 3).values():
            self.assertIs(type(total), int)

    def test_soma_das_categorias_bate_com_total_do_mes(self):
        for mes in (2, 3, 4):
            with self.subTest(mes=mes):
                self.assertEqual(
                    sum(fechar_mes(self.lancamentos, mes).values()),
                    total_do_mes(self.lancamentos, mes),
                )

    def test_data_e_dia_mes(self):
        # "03/04" é 3 de abril, não 4 de março.
        self.assertEqual(fechar_mes(self.lancamentos, 4), {"transporte": -9999})

    def test_mes_sem_lancamentos_da_dict_vazio(self):
        self.assertEqual(fechar_mes(self.lancamentos, 7), {})
        self.assertEqual(fechar_mes([], 7), {})

    def test_mes_fora_de_1_a_12(self):
        for mes in (0, 13, "3", 3.0, True):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                fechar_mes([], mes)

    def test_lancamento_invalido_de_outro_mes_tambem_falha(self):
        for ruim in (lanc("03/04", "12.50", "x"), lanc("31/04", "1,00", "x")):
            with self.subTest(ruim=ruim), self.assertRaises(ValueError):
                fechar_mes([ruim], 3)


if __name__ == "__main__":
    unittest.main()
