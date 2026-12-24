import copy
import datetime
import os
import unittest

from fecha_mes import lancamentos_do_mes, ler_extrato, totais_por_categoria

EXTRATO = os.path.join(
    os.path.dirname(__file__), "..", "dados", "originais", "extrato-exemplo.csv"
)
CATEGORIAS = ["mercado", "transporte", "lazer", "outros"]


def _lanc(descricao, centavos, dia=10, mes=3):
    return {
        "data": datetime.date(2026, mes, dia),
        "descricao": descricao,
        "centavos": centavos,
    }


class TotaisPorCategoriaTest(unittest.TestCase):
    def test_lista_vazia_da_as_4_categorias_zeradas(self):
        totais = totais_por_categoria([])
        self.assertEqual(totais, dict.fromkeys(CATEGORIAS, 0))
        self.assertEqual(list(totais), CATEGORIAS)

    def test_marco_do_exemplo(self):
        marco = lancamentos_do_mes(ler_extrato(EXTRATO), "03/2026")
        totais = totais_por_categoria(marco)
        self.assertEqual(
            totais,
            {"mercado": -60160, "transporte": 0, "lazer": 0, "outros": 480490},
        )
        self.assertEqual(list(totais), CATEGORIAS)
        self.assertEqual(sum(totais.values()), 420330)

    def test_soma_dos_totais_e_a_soma_da_entrada(self):
        entrada = [
            _lanc("MERCADO X", -1001),
            _lanc("UBER", -333),
            _lanc("CINEMA", -2500),
            _lanc("SALARIO", 500000),
        ]
        totais = totais_por_categoria(entrada)
        self.assertEqual(sum(totais.values()), sum(l["centavos"] for l in entrada))

    def test_estorno_abate_a_categoria_da_compra(self):
        entrada = [_lanc("UBER *VIAGEM", -100), _lanc("ESTORNO UBER *VIAGEM", 100)]
        self.assertEqual(totais_por_categoria(entrada)["transporte"], 0)

    def test_estorno_abate_mesmo_com_compra_em_outro_mes(self):
        ex = ler_extrato(EXTRATO)
        marco = totais_por_categoria(lancamentos_do_mes(ex, "03/2026"))
        # A compra de 25/02 (-210,40) fica fora; o estorno de 04/03 abate março.
        self.assertEqual(marco["mercado"], -51240 + 21040 - 28760 - 1200)

    def test_parcela_entra_so_com_o_valor_da_linha(self):
        entrada = [_lanc("LOJA CASA BOA PARC 03/06", -15000, dia=15)]
        self.assertEqual(totais_por_categoria(entrada)["outros"], -15000)

    def test_nao_altera_a_entrada(self):
        entrada = [_lanc("MERCADO", -100), _lanc("BAR", -200)]
        antes = copy.deepcopy(entrada)
        totais_por_categoria(entrada)
        self.assertEqual(entrada, antes)

    def test_valores_sao_int(self):
        totais = totais_por_categoria([_lanc("MERCADO", -1), _lanc("UBER", 2)])
        for categoria, valor in totais.items():
            with self.subTest(categoria=categoria):
                self.assertIs(type(valor), int)

    def test_centavos_que_nao_sao_int(self):
        for centavos in (1.5, "100", None, True):
            with self.subTest(centavos=centavos), self.assertRaises(ValueError):
                totais_por_categoria([_lanc("MERCADO", centavos)])


if __name__ == "__main__":
    unittest.main()
