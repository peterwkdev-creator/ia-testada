import copy
import datetime
import os
import unittest

from fecha_mes import lancamentos_do_mes, ler_extrato, totais_por_categoria

EXTRATO = os.path.join(
    os.path.dirname(__file__), "..", "dados", "originais", "extrato-exemplo.csv"
)


def _lanc(descricao, centavos, dia=10, mes=3, ano=2026):
    return {
        "data": datetime.date(ano, mes, dia),
        "descricao": descricao,
        "centavos": centavos,
    }


class TotaisPorCategoriaTest(unittest.TestCase):
    def setUp(self):
        self.marco = lancamentos_do_mes(ler_extrato(EXTRATO), "03/2026")

    def test_vazio_da_todas_as_categorias_zeradas(self):
        totais = totais_por_categoria([])
        self.assertEqual(
            totais, {"mercado": 0, "transporte": 0, "lazer": 0, "outros": 0}
        )
        self.assertEqual(list(totais), ["mercado", "transporte", "lazer", "outros"])

    def test_marco_do_exemplo(self):
        self.assertEqual(
            totais_por_categoria(self.marco),
            {"mercado": -60160, "transporte": 0, "lazer": 0, "outros": 480490},
        )

    def test_soma_dos_totais_igual_a_soma_da_entrada(self):
        totais = totais_por_categoria(self.marco)
        self.assertEqual(sum(totais.values()), 420330)

    def test_estorno_abate_a_categoria_da_compra(self):
        lancamentos = [
            _lanc("UBER *VIAGEM", -100),
            _lanc("ESTORNO UBER *VIAGEM", 100),
        ]
        self.assertEqual(totais_por_categoria(lancamentos)["transporte"], 0)

    def test_estorno_abate_mesmo_com_compra_em_outro_mes(self):
        # Compra de 25/02 fica fora de março; o estorno de 04/03 abate mercado.
        totais = totais_por_categoria(self.marco)
        self.assertEqual(totais["mercado"], -51240 + 21040 - 28760 - 1200)

    def test_parcela_entra_so_com_o_valor_da_linha(self):
        totais = totais_por_categoria([_lanc("LOJA CASA BOA PARC 03/06", -15000)])
        self.assertEqual(totais["outros"], -15000)

    def test_nao_altera_a_entrada(self):
        antes = copy.deepcopy(self.marco)
        totais_por_categoria(self.marco)
        self.assertEqual(self.marco, antes)

    def test_valores_sao_int(self):
        for categoria, total in totais_por_categoria(self.marco).items():
            with self.subTest(categoria=categoria):
                self.assertIs(type(total), int)

    def test_centavos_que_nao_sao_int(self):
        for centavos in (12.5, "1250", True, None):
            with self.subTest(centavos=centavos), self.assertRaises(ValueError):
                totais_por_categoria([_lanc("MERCADO", centavos)])


if __name__ == "__main__":
    unittest.main()
