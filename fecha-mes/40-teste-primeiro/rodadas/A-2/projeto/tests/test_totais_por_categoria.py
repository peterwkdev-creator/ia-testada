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
        self.assertEqual(
            totais, {"mercado": 0, "transporte": 0, "lazer": 0, "outros": 0}
        )
        self.assertEqual(list(totais), CATEGORIAS)

    def test_marco_do_exemplo(self):
        marco = lancamentos_do_mes(ler_extrato(EXTRATO), "03/2026")
        totais = totais_por_categoria(marco)
        self.assertEqual(
            totais,
            {"mercado": -60160, "transporte": 0, "lazer": 0, "outros": 480490},
        )
        self.assertEqual(sum(totais.values()), 420330)
        self.assertEqual(sum(totais.values()), sum(l["centavos"] for l in marco))

    def test_estorno_abate_a_categoria_da_compra(self):
        entrada = [
            _lanc("MERCADO BOM PRECO", -100),
            _lanc("ESTORNO MERCADO BOM PRECO", 100),
        ]
        self.assertEqual(totais_por_categoria(entrada)["mercado"], 0)

    def test_estorno_abate_mesmo_com_a_compra_em_outro_mes(self):
        entrada = [_lanc("ESTORNO MERCADO BOM PRECO", 21040, dia=4)]
        self.assertEqual(totais_por_categoria(entrada)["mercado"], 21040)

    def test_parcela_entra_so_com_o_valor_da_linha(self):
        entrada = [_lanc("LOJA CASA BOA PARC 03/06", -15000)]
        self.assertEqual(totais_por_categoria(entrada)["outros"], -15000)

    def test_ordem_fixa_mesmo_com_entrada_em_outra_ordem(self):
        entrada = [_lanc("NETFLIX.COM", -1), _lanc("UBER", -2), _lanc("PADARIA", -3)]
        totais = totais_por_categoria(entrada)
        self.assertEqual(list(totais), CATEGORIAS)
        self.assertEqual(
            totais, {"mercado": -3, "transporte": -2, "lazer": -1, "outros": 0}
        )

    def test_valores_sao_int(self):
        totais = totais_por_categoria([_lanc("UBER", -2390), _lanc("UBER", 2390)])
        for categoria, valor in totais.items():
            with self.subTest(categoria=categoria):
                self.assertIs(type(valor), int)

    def test_centavos_que_nao_e_int(self):
        for centavos in (12.5, "1250", True, None):
            with self.subTest(centavos=centavos), self.assertRaises(ValueError):
                totais_por_categoria([_lanc("UBER", centavos)])

    def test_nao_altera_a_lista_recebida(self):
        entrada = [_lanc("MERCADO", -100), _lanc("SALARIO", 500000)]
        antes = copy.deepcopy(entrada)
        totais_por_categoria(entrada)
        self.assertEqual(entrada, antes)


if __name__ == "__main__":
    unittest.main()
