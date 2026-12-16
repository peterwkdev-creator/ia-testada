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
    def test_soma_por_categoria_so_do_mes(self):
        lancamentos = [
            lanc(25, 2, "MERCADO BOM PRECO", -21040),  # fevereiro, fica fora
            lanc(2, 3, "SALARIO EMPRESA FICTICIA", 500000),
            lanc(3, 3, "MERCADO BOM PRECO", -51240),
            lanc(12, 3, "MERCADO BOM PRECO", -28760),
            lanc(20, 3, "PADARIA DA ESQUINA", -1200),
            lanc(8, 3, "UBER *VIAGEM", -2390),
            lanc(5, 3, "FARMACIA SAUDE", -4510),
            lanc(1, 4, "MERCADO BOM PRECO", -123456),  # abril, fica fora
        ]
        self.assertEqual(
            fechar_mes(lancamentos, 3),
            {"outros": 495490, "mercado": -81200, "transporte": -2390},
        )

    def test_estorno_desconta_na_mesma_categoria(self):
        lancamentos = [
            lanc(3, 3, "MERCADO BOM PRECO", -51240),
            lanc(4, 3, "ESTORNO MERCADO BOM PRECO", 21040),
            lanc(8, 3, "UBER *VIAGEM", -2390),
            lanc(8, 3, "ESTORNO UBER *VIAGEM", 2390),
        ]
        self.assertEqual(
            fechar_mes(lancamentos, 3), {"mercado": -30200, "transporte": 0}
        )

    def test_totais_sao_int(self):
        totais = fechar_mes([lanc(10, 1, "cinema", -10), lanc(11, 1, "bar", -20)], 1)
        self.assertEqual(totais, {"lazer": -30})
        self.assertIs(type(totais["lazer"]), int)

    def test_mes_sem_lancamentos_da_vazio(self):
        self.assertEqual(fechar_mes([lanc(3, 4, "padaria", -1250)], 7), {})
        self.assertEqual(fechar_mes([], 7), {})

    def test_mes_fora_de_1_a_12(self):
        for mes in (0, 13, -1, "4", 4.0, True):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                fechar_mes([], mes)


if __name__ == "__main__":
    unittest.main()
