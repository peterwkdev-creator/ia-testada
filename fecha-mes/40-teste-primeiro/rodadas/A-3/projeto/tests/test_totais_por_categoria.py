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
    def test_lista_vazia_da_as_4_categorias_zeradas(self):
        self.assertEqual(
            totais_por_categoria([]),
            {"mercado": 0, "transporte": 0, "lazer": 0, "outros": 0},
        )

    def test_ordem_fixa_das_categorias(self):
        totais = totais_por_categoria([_lanc("NETFLIX.COM", -100)])
        self.assertEqual(list(totais), ["mercado", "transporte", "lazer", "outros"])

    def test_marco_do_exemplo(self):
        marco = lancamentos_do_mes(ler_extrato(EXTRATO), "03/2026")
        totais = totais_por_categoria(marco)
        self.assertEqual(
            totais,
            {"mercado": -60160, "transporte": 0, "lazer": 0, "outros": 480490},
        )
        self.assertEqual(sum(totais.values()), sum(l["centavos"] for l in marco))
        self.assertEqual(sum(totais.values()), 420330)

    def test_soma_com_sinal_por_categoria(self):
        entrada = [
            _lanc("MERCADO BOM PRECO", -1250),
            _lanc("Padaria", -350),
            _lanc("UBER *VIAGEM", -2390),
            _lanc("Cinema", -3000),
            _lanc("SALARIO", 500000),
        ]
        self.assertEqual(
            totais_por_categoria(entrada),
            {"mercado": -1600, "transporte": -2390, "lazer": -3000, "outros": 500000},
        )

    def test_estorno_abate_a_categoria_da_compra(self):
        entrada = [_lanc("UBER *VIAGEM", -100), _lanc("ESTORNO UBER *VIAGEM", 100)]
        self.assertEqual(totais_por_categoria(entrada)["transporte"], 0)

    def test_estorno_abate_mesmo_com_a_compra_em_outro_mes(self):
        # A compra é de 25/02; o estorno de 04/03 (+210,40) abate março.
        marco = lancamentos_do_mes(ler_extrato(EXTRATO), "03/2026")
        sem_estorno = [
            l for l in marco if not l["descricao"].startswith("ESTORNO MERCADO")
        ]
        diferenca = (
            totais_por_categoria(marco)["mercado"]
            - totais_por_categoria(sem_estorno)["mercado"]
        )
        self.assertEqual(diferenca, 21040)

    def test_parcela_entra_so_com_o_valor_da_linha(self):
        totais = totais_por_categoria([_lanc("LOJA CASA BOA PARC 03/06", -15000)])
        self.assertEqual(totais["outros"], -15000)

    def test_valores_sao_int(self):
        totais = totais_por_categoria([_lanc("MERCADO", -1), _lanc("X", 2)])
        for categoria, valor in totais.items():
            with self.subTest(categoria=categoria):
                self.assertIs(type(valor), int)

    def test_nao_altera_a_lista_recebida(self):
        entrada = [_lanc("MERCADO", -100), _lanc("ESTORNO MERCADO", 100)]
        antes = copy.deepcopy(entrada)
        totais_por_categoria(entrada)
        self.assertEqual(entrada, antes)

    def test_centavos_que_nao_sao_int(self):
        for centavos in (12.5, "1250", None, True):
            with self.subTest(centavos=centavos), self.assertRaises(ValueError):
                totais_por_categoria([_lanc("MERCADO", centavos)])


if __name__ == "__main__":
    unittest.main()
