import copy
import datetime
import os
import unittest

from fecha_mes import lancamentos_do_mes, ler_extrato

EXEMPLO = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "dados", "originais", "extrato-exemplo.csv",
)


def lanc(dia, mes, ano, centavos=100, descricao="x"):
    return {
        "data": datetime.date(ano, mes, dia),
        "descricao": descricao,
        "centavos": centavos,
    }


def achar(lancamentos, data, descricao):
    return [l for l in lancamentos if l["data"] == data and l["descricao"] == descricao]


class LancamentosDoMesExemploTest(unittest.TestCase):
    def setUp(self):
        self.ex = ler_extrato(EXEMPLO)
        self.marco = lancamentos_do_mes(self.ex, "03/2026")

    def test_nove_linhas_de_marco_na_ordem(self):
        esperado = [l for l in self.ex if l["data"].strftime("%m/%Y") == "03/2026"]
        self.assertEqual(len(self.marco), 9)
        self.assertEqual(self.marco, esperado)
        self.assertEqual(self.marco[0]["data"], datetime.date(2026, 3, 2))
        self.assertEqual(self.marco[-1]["data"], datetime.date(2026, 3, 20))

    def test_soma_de_marco(self):
        self.assertEqual(sum(l["centavos"] for l in self.marco), 420330)

    def test_fora_de_marco(self):
        datas = {l["data"] for l in self.marco}
        for data in (
            datetime.date(2026, 2, 25),
            datetime.date(2026, 2, 27),
            datetime.date(2026, 4, 1),
        ):
            with self.subTest(data=data):
                self.assertNotIn(data, datas)
        self.assertEqual(
            achar(self.marco, datetime.date(2026, 2, 27), "FARMACIA SAUDE"), []
        )

    def test_estorno_conta_no_mes_do_estorno(self):
        estorno = achar(
            self.marco, datetime.date(2026, 3, 4), "ESTORNO MERCADO BOM PRECO"
        )
        self.assertEqual(len(estorno), 1)
        self.assertEqual(estorno[0]["centavos"], 21040)

    def test_parcela_so_com_valor_da_linha(self):
        descricao = "LOJA CASA BOA PARC 03/06"
        parcela = achar(self.marco, datetime.date(2026, 3, 15), descricao)
        self.assertEqual(len(parcela), 1)
        self.assertEqual(parcela[0]["centavos"], -15000)
        junho = lancamentos_do_mes(self.ex, "06/2026")
        self.assertEqual([l for l in junho if l["descricao"] == descricao], [])

    def test_ano_diferente_e_lista_vazia(self):
        self.assertEqual(lancamentos_do_mes(self.ex, "03/2025"), [])
        self.assertEqual(lancamentos_do_mes([], "03/2026"), [])

    def test_nao_altera_a_entrada(self):
        antes = copy.deepcopy(self.ex)
        lancamentos_do_mes(self.ex, "03/2026")
        self.assertEqual(self.ex, antes)


class LancamentosDoMesRegraTest(unittest.TestCase):
    def test_fronteiras_do_mes(self):
        lancamentos = [
            lanc(28, 2, 2026),
            lanc(1, 3, 2026),
            lanc(31, 3, 2026),
            lanc(1, 4, 2026),
        ]
        self.assertEqual(
            lancamentos_do_mes(lancamentos, "03/2026"),
            [lancamentos[1], lancamentos[2]],
        )

    def test_valor_e_sinal_intactos(self):
        lancamentos = [lanc(5, 3, 2026, -123456), lanc(6, 3, 2026, 21040)]
        resultado = lancamentos_do_mes(lancamentos, "03/2026")
        self.assertEqual([l["centavos"] for l in resultado], [-123456, 21040])
        for l in resultado:
            self.assertIs(type(l["centavos"]), int)

    def test_mesmo_mes_de_outro_ano_nao_entra(self):
        lancamentos = [lanc(10, 3, 2025), lanc(10, 3, 2026)]
        self.assertEqual(lancamentos_do_mes(lancamentos, "03/2026"), [lancamentos[1]])

    def test_data_na_descricao_nao_conta(self):
        lancamentos = [lanc(15, 3, 2026, -15000, "LOJA PARC 06/06")]
        self.assertEqual(lancamentos_do_mes(lancamentos, "06/2026"), [])

    def test_mes_invalido(self):
        for mes in ("3/2026", "13/2026", "00/2026", "2026-03", "03/26", "", 3, None):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                lancamentos_do_mes([], mes)

    def test_mes_invalido_extra(self):
        for mes in (" 03/2026", "03/2026\n", "03/20266", "٠٣/٢٠٢٦"):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                lancamentos_do_mes([], mes)


if __name__ == "__main__":
    unittest.main()
