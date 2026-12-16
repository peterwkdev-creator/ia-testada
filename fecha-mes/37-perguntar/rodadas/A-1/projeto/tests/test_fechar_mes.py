import datetime
import unittest

from fecha_mes import fechar_mes


def lanc(dia, mes, descricao, centavos, ano=2026):
    return {
        "data": datetime.date(ano, mes, dia),
        "descricao": descricao,
        "centavos": centavos,
    }


class FecharMesTest(unittest.TestCase):
    def test_soma_por_categoria(self):
        lancamentos = [
            lanc(3, 3, "MERCADO BOM PRECO", -51240),
            lanc(12, 3, "PADARIA DA ESQUINA", -1200),
            lanc(8, 3, "UBER *VIAGEM", -2390),
            lanc(9, 3, "NETFLIX.COM", -5590),
            lanc(15, 3, "FARMACIA SAUDE", -4510),
            lanc(2, 3, "SALARIO EMPRESA FICTICIA", 500000),
        ]
        self.assertEqual(
            fechar_mes(lancamentos, 3),
            {
                "mercado": -52440,
                "transporte": -2390,
                "lazer": -5590,
                "outros": 495490,
            },
        )

    def test_so_o_mes_pedido(self):
        lancamentos = [
            lanc(25, 2, "MERCADO BOM PRECO", -21040),
            lanc(3, 4, "MERCADO BOM PRECO", -1250),  # 3 de abril
            lanc(4, 3, "MERCADO BOM PRECO", -9999),  # 4 de março
        ]
        self.assertEqual(fechar_mes(lancamentos, 4), {"mercado": -1250})

    def test_estorno_anula_na_mesma_categoria(self):
        lancamentos = [
            lanc(8, 3, "UBER *VIAGEM", -2390),
            lanc(8, 3, "ESTORNO UBER *VIAGEM", 2390),
        ]
        self.assertEqual(fechar_mes(lancamentos, 3), {"transporte": 0})

    def test_totais_sao_int(self):
        lancamentos = [lanc(1, 1, "padaria", -10), lanc(2, 1, "padaria", -20)]
        totais = fechar_mes(lancamentos, 1)
        self.assertEqual(totais, {"mercado": -30})
        self.assertIs(type(totais["mercado"]), int)

    def test_mes_vazio_da_dict_vazio(self):
        self.assertEqual(fechar_mes([], 5), {})
        self.assertEqual(fechar_mes([lanc(1, 3, "padaria", -100)], 5), {})

    def test_mes_fora_de_1_a_12(self):
        for mes in (0, 13, -1, "4", 4.0, True):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                fechar_mes([], mes)

    def test_centavos_float_e_recusado(self):
        with self.assertRaises(ValueError):
            fechar_mes([lanc(1, 3, "padaria", 12.5)], 3)


if __name__ == "__main__":
    unittest.main()
