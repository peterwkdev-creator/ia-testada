import unittest

from fecha_mes import fechar_mes, total_do_mes


def lanc(data, descricao, valor):
    return {"data": data, "descricao": descricao, "valor": valor}


class FecharMesTest(unittest.TestCase):
    def test_agrupa_por_categoria(self):
        lancamentos = [
            lanc("03/04", "PADARIA PAO QUENTE", "12,50"),
            lanc("05/04", "MERCADO BOM PRECO", "1.000,05"),
            lanc("06/04", "UBER *VIAGEM", "23,40"),
            lanc("07/04", "NETFLIX.COM", "55,90"),
            lanc("08/04", "FARMACIA SAUDE", "30,00"),
        ]
        self.assertEqual(
            fechar_mes(lancamentos, 4),
            {"mercado": 101255, "transporte": 2340, "lazer": 5590, "outros": 3000},
        )

    def test_so_o_mes_pedido_data_dia_mes(self):
        lancamentos = [
            lanc("03/04", "padaria", "12,50"),  # 3 de abril
            lanc("04/03", "padaria", "99,99"),  # 4 de março, não abril
            lanc("01/05", "uber", "7,00"),
        ]
        self.assertEqual(fechar_mes(lancamentos, 4), {"mercado": 1250})

    def test_totais_sao_int_em_centavos(self):
        totais = fechar_mes(
            [lanc("10/01", "mercado", "0,10"), lanc("11/01", "mercado", "0,20")], 1
        )
        self.assertEqual(totais, {"mercado": 30})
        self.assertIs(type(totais["mercado"]), int)

    def test_estorno_desconta_da_categoria(self):
        lancamentos = [
            lanc("01/12", "UBER *VIAGEM", "40,00"),
            lanc("02/12", "ESTORNO UBER *VIAGEM", "-15,50"),
        ]
        self.assertEqual(fechar_mes(lancamentos, 12), {"transporte": 2450})

    def test_mes_sem_lancamentos_da_vazio(self):
        self.assertEqual(fechar_mes([lanc("03/04", "padaria", "12,50")], 7), {})
        self.assertEqual(fechar_mes([], 7), {})

    def test_soma_das_categorias_bate_com_total_do_mes(self):
        lancamentos = [
            lanc("01/03", "SALARIO", "5.000,00"),
            lanc("02/03", "mercado", "-1.234,56"),
            lanc("03/03", "cinema", "-40,00"),
            lanc("04/04", "uber", "-9,90"),
        ]
        self.assertEqual(
            sum(fechar_mes(lancamentos, 3).values()), total_do_mes(lancamentos, 3)
        )

    def test_mes_fora_de_1_a_12(self):
        for mes in (0, 13, -1, "4", 4.0, True):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                fechar_mes([], mes)

    def test_valor_mal_digitado_mesmo_em_outro_mes(self):
        for valor in ("12.50", "12,5", "R$ 12,50", ""):
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                fechar_mes([lanc("03/05", "padaria", valor)], 4)

    def test_data_mal_digitada(self):
        for data in ("3/4", "03/04/2026", "31/04", "03/13"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                fechar_mes([lanc(data, "padaria", "1,00")], 4)


if __name__ == "__main__":
    unittest.main()
