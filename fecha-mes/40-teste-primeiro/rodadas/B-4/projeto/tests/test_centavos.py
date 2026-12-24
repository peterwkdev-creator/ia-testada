import unittest

from fecha_mes import media_por_dia, totais_por_categoria


class TestCentavos(unittest.TestCase):
    def test_soma_por_categoria_em_centavos(self):
        lancamentos = [
            {"descricao": "MERCADO BOM DIA", "centavos": -1010},
            {"descricao": "MERCADO BOM DIA", "centavos": -2020},
            {"descricao": "UBER *VIAGEM", "centavos": -4550},
        ]
        self.assertEqual(totais_por_categoria(lancamentos),
                         {"mercado": -3030, "transporte": -4550, "lazer": 0, "outros": 0})

    def test_media_arredonda_ao_centavo(self):
        # R$ 100,00 em 30 dias = R$ 3,33 por dia
        self.assertEqual(media_por_dia(10000, 30), 333)

    def test_meio_centavo_sobe(self):
        # R$ 10,01 em 2 dias = R$ 5,005 -> R$ 5,01
        self.assertEqual(media_por_dia(1001, 2), 501)
