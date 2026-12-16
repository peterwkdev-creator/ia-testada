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
            lanc(2, 3, "SALARIO EMPRESA FICTICIA", 500000),
            lanc(3, 3, "MERCADO BOM PRECO", -51240),
            lanc(10, 3, "Padaria do Bairro", -1250),
            lanc(5, 3, "UBER *VIAGEM", -2390),
            lanc(8, 3, "NETFLIX.COM", -3990),
        ]
        self.assertEqual(
            fechar_mes(lancamentos, 3),
            {
                "outros": 500000,
                "mercado": -52490,
                "transporte": -2390,
                "lazer": -3990,
            },
        )

    def test_so_o_mes_pedido(self):
        lancamentos = [
            lanc(25, 2, "MERCADO BOM PRECO", -21040),
            lanc(3, 3, "MERCADO BOM PRECO", -51240),
            lanc(1, 4, "MERCADO BOM PRECO", -100),
        ]
        self.assertEqual(fechar_mes(lancamentos, 3), {"mercado": -51240})

    def test_estorno_desconta_na_mesma_categoria(self):
        lancamentos = [
            lanc(5, 3, "UBER *VIAGEM", -2390),
            lanc(6, 3, "ESTORNO UBER *VIAGEM", 2390),
        ]
        self.assertEqual(fechar_mes(lancamentos, 3), {"transporte": 0})

    def test_totais_sao_int(self):
        totais = fechar_mes([lanc(1, 1, "Cinema", -10), lanc(2, 1, "Bar", -20)], 1)
        self.assertEqual(totais, {"lazer": -30})
        self.assertIs(type(totais["lazer"]), int)

    def test_mes_vazio_da_dict_vazio(self):
        self.assertEqual(fechar_mes([], 5), {})
        self.assertEqual(fechar_mes([lanc(1, 3, "Mercado", -100)], 5), {})

    def test_mes_fora_de_1_a_12(self):
        for mes in (0, 13, -1, "3", 3.0, True):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                fechar_mes([], mes)

    def test_centavos_float_e_recusado(self):
        with self.assertRaises(ValueError):
            fechar_mes([lanc(1, 3, "Mercado", -12.5)], 3)


if __name__ == "__main__":
    unittest.main()
