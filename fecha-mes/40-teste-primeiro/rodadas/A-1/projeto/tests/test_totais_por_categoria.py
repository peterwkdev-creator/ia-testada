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
        self.ex = ler_extrato(EXTRATO)
        self.marco = lancamentos_do_mes(self.ex, "03/2026")

    def test_vazio_da_as_4_categorias_zeradas_em_ordem(self):
        totais = totais_por_categoria([])
        self.assertEqual(
            list(totais.items()),
            [("mercado", 0), ("transporte", 0), ("lazer", 0), ("outros", 0)],
        )

    def test_marco_do_exemplo(self):
        totais = totais_por_categoria(self.marco)
        self.assertEqual(
            totais,
            {"mercado": -60160, "transporte": 0, "lazer": 0, "outros": 480490},
        )
        self.assertEqual(
            list(totais), ["mercado", "transporte", "lazer", "outros"]
        )

    def test_soma_dos_totais_e_soma_da_entrada(self):
        totais = totais_por_categoria(self.marco)
        self.assertEqual(sum(totais.values()), 420330)
        self.assertEqual(
            sum(totais.values()), sum(l["centavos"] for l in self.marco)
        )

    def test_estorno_abate_a_categoria_da_compra(self):
        totais = totais_por_categoria(
            [_lanc("UBER *VIAGEM", -100), _lanc("ESTORNO UBER *VIAGEM", 100)]
        )
        self.assertEqual(totais["transporte"], 0)

    def test_estorno_de_marco_abate_com_compra_em_fevereiro(self):
        totais = totais_por_categoria(
            [_lanc("ESTORNO MERCADO BOM PRECO", 21040, dia=4)]
        )
        self.assertEqual(totais["mercado"], 21040)

    def test_parcela_entra_so_com_o_valor_da_linha(self):
        parcela = [l for l in self.marco if "PARC" in l["descricao"]]
        self.assertEqual(totais_por_categoria(parcela)["outros"], -15000)

    def test_nao_altera_a_entrada(self):
        antes = copy.deepcopy(self.marco)
        totais_por_categoria(self.marco)
        self.assertEqual(self.marco, antes)

    def test_valores_sao_int(self):
        for categoria, total in totais_por_categoria(self.marco).items():
            with self.subTest(categoria=categoria):
                self.assertIs(type(total), int)

    def test_centavos_que_nao_e_int(self):
        for centavos in (1.5, "100", None, True):
            with self.subTest(centavos=centavos), self.assertRaises(ValueError):
                totais_por_categoria([_lanc("MERCADO", centavos)])


if __name__ == "__main__":
    unittest.main()
