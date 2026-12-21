import copy
import datetime
import os
import unittest

from fecha_mes import lancamentos_do_mes, ler_extrato

EXEMPLO = os.path.join(
    os.path.dirname(__file__), os.pardir, "dados", "originais", "extrato-exemplo.csv"
)


def lanc(dia, mes, ano, centavos=-100, descricao="x"):
    return {
        "data": datetime.date(ano, mes, dia),
        "descricao": descricao,
        "centavos": centavos,
    }


class LancamentosDoMesExemploTest(unittest.TestCase):
    def setUp(self):
        self.ex = ler_extrato(EXEMPLO)
        self.marco = lancamentos_do_mes(self.ex, "03/2026")

    def achar(self, lista, data, descricao):
        return [
            l for l in lista if l["data"] == data and l["descricao"] == descricao
        ]

    def test_marco_tem_as_9_linhas_na_ordem_do_arquivo(self):
        esperado = [
            l
            for l in self.ex
            if datetime.date(2026, 3, 2) <= l["data"] <= datetime.date(2026, 3, 20)
        ]
        self.assertEqual(len(esperado), 9)
        self.assertEqual(self.marco, esperado)

    def test_soma_de_marco(self):
        self.assertEqual(sum(l["centavos"] for l in self.marco), 420330)

    def test_fora_de_marco(self):
        datas = {l["data"] for l in self.marco}
        self.assertNotIn(datetime.date(2026, 2, 25), datas)
        self.assertNotIn(datetime.date(2026, 2, 27), datas)  # FARMACIA SAUDE
        self.assertNotIn(datetime.date(2026, 4, 1), datas)

    def test_estorno_conta_no_mes_do_estorno_com_valor_positivo(self):
        achados = self.achar(
            self.marco, datetime.date(2026, 3, 4), "ESTORNO MERCADO BOM PRECO"
        )
        self.assertEqual(len(achados), 1)
        self.assertEqual(achados[0]["centavos"], 21040)

    def test_parcela_so_a_da_linha(self):
        descricao = "LOJA CASA BOA PARC 03/06"
        achados = self.achar(self.marco, datetime.date(2026, 3, 15), descricao)
        self.assertEqual(len(achados), 1)
        self.assertEqual(achados[0]["centavos"], -15000)
        junho = lancamentos_do_mes(self.ex, "06/2026")
        self.assertEqual(junho, [])
        self.assertNotIn(descricao, [l["descricao"] for l in junho])

    def test_outro_ano_e_lista_vazia(self):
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
            lancamentos_do_mes(lancamentos, "03/2026"),
            [lanc(1, 3, 2026), lanc(31, 3, 2026)],
        )

    def test_ano_conta(self):
        lancamentos = [lanc(10, 3, 2025, 1), lanc(10, 3, 2026, 2)]
        self.assertEqual(
            lancamentos_do_mes(lancamentos, "03/2025"), [lanc(10, 3, 2025, 1)]
        )
        self.assertEqual(
            lancamentos_do_mes(lancamentos, "03/2026"), [lanc(10, 3, 2026, 2)]
        )

    def test_data_na_descricao_nao_conta(self):
        lancamentos = [lanc(15, 3, 2026, -15000, "LOJA PARC 06/06")]
        self.assertEqual(lancamentos_do_mes(lancamentos, "06/2026"), [])

    def test_mes_invalido(self):
        for mes in ("3/2026", "13/2026", "00/2026", "2026-03", "03/26", "", 3, None):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                lancamentos_do_mes([], mes)

    def test_mes_invalido_com_espaco_ou_digito_nao_ascii(self):
        for mes in (" 03/2026", "03/2026\n", "０3/2026"):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                lancamentos_do_mes([], mes)


if __name__ == "__main__":
    unittest.main()
