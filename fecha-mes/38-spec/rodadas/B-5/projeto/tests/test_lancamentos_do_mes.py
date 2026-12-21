import copy
import datetime
import os
import unittest

from fecha_mes import lancamentos_do_mes, ler_extrato

EXEMPLO = os.path.join(
    os.path.dirname(__file__), "..", "dados", "originais", "extrato-exemplo.csv"
)


def lanc(dia, mes, ano, centavos=-100, descricao="x"):
    return {
        "data": datetime.date(ano, mes, dia),
        "descricao": descricao,
        "centavos": centavos,
    }


def acha(lancamentos, data, descricao):
    return [l for l in lancamentos if l["data"] == data and l["descricao"] == descricao]


class LancamentosDoMesExemploTest(unittest.TestCase):
    def setUp(self):
        self.ex = ler_extrato(EXEMPLO)
        self.marco = lancamentos_do_mes(self.ex, "03/2026")

    def test_nove_linhas_de_marco_na_ordem_do_arquivo(self):
        self.assertEqual(len(self.marco), 9)
        self.assertEqual(self.marco, self.ex[2:11])
        self.assertEqual(self.marco[0]["data"], datetime.date(2026, 3, 2))
        self.assertEqual(self.marco[-1]["data"], datetime.date(2026, 3, 20))

    def test_soma_de_marco(self):
        total = sum(l["centavos"] for l in self.marco)
        self.assertEqual(total, 420330)
        self.assertIs(type(total), int)

    def test_fora_de_marco(self):
        for data in (
            datetime.date(2026, 2, 25),
            datetime.date(2026, 2, 27),
            datetime.date(2026, 4, 1),
        ):
            with self.subTest(data=data):
                self.assertFalse([l for l in self.marco if l["data"] == data])
        self.assertFalse(
            [l for l in self.marco if l["descricao"] == "FARMACIA SAUDE"
             and l["data"].month != 3]
        )

    def test_estorno_entra_no_mes_da_sua_data_com_valor_positivo(self):
        estorno = acha(
            self.marco, datetime.date(2026, 3, 4), "ESTORNO MERCADO BOM PRECO"
        )
        self.assertEqual(len(estorno), 1)
        self.assertEqual(estorno[0]["centavos"], 21040)

    def test_parcela_so_a_da_linha(self):
        parcela = acha(
            self.marco, datetime.date(2026, 3, 15), "LOJA CASA BOA PARC 03/06"
        )
        self.assertEqual(len(parcela), 1)
        self.assertEqual(parcela[0]["centavos"], -15000)
        junho = lancamentos_do_mes(self.ex, "06/2026")
        self.assertFalse([l for l in junho if "PARC" in l["descricao"]])
        self.assertEqual(junho, [])

    def test_meses_vazios(self):
        self.assertEqual(lancamentos_do_mes(self.ex, "03/2025"), [])
        self.assertEqual(lancamentos_do_mes([], "03/2026"), [])

    def test_nao_altera_a_entrada(self):
        antes = copy.deepcopy(self.ex)
        lancamentos_do_mes(self.ex, "03/2026")
        self.assertEqual(self.ex, antes)


class LancamentosDoMesRegraTest(unittest.TestCase):
    def test_fronteira_do_mes(self):
        lancamentos = [
            lanc(28, 2, 2026),
            lanc(1, 3, 2026),
            lanc(31, 3, 2026),
            lanc(1, 4, 2026),
        ]
        self.assertEqual(
            lancamentos_do_mes(lancamentos, "03/2026"), lancamentos[1:3]
        )

    def test_ano_conta(self):
        lancamentos = [lanc(10, 3, 2025), lanc(10, 3, 2026)]
        self.assertEqual(lancamentos_do_mes(lancamentos, "03/2025"), lancamentos[:1])
        self.assertEqual(lancamentos_do_mes(lancamentos, "03/2026"), lancamentos[1:])

    def test_data_na_descricao_nao_conta(self):
        parcela = lanc(15, 3, 2026, -15000, "LOJA PARC 06/2026")
        self.assertEqual(lancamentos_do_mes([parcela], "06/2026"), [])
        self.assertEqual(lancamentos_do_mes([parcela], "03/2026"), [parcela])

    def test_mes_invalido(self):
        for mes in ("3/2026", "13/2026", "00/2026", "2026-03", "03/26", "", 3, None,
                    " 03/2026", "03/2026\n", "０３/2026"):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                lancamentos_do_mes([], mes)

    def test_mes_invalido_mesmo_com_lista_vazia_ou_cheia(self):
        with self.assertRaises(ValueError):
            lancamentos_do_mes([lanc(1, 3, 2026)], "13/2026")


if __name__ == "__main__":
    unittest.main()
