import copy
import datetime
import os
import unittest

from fecha_mes import lancamentos_do_mes, ler_extrato

EXEMPLO = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "dados", "originais", "extrato-exemplo.csv",
)


def lanc(dia, mes, ano, centavos=-100, descricao="x"):
    return {
        "data": datetime.date(ano, mes, dia),
        "descricao": descricao,
        "centavos": centavos,
    }


def achar(lancamentos, data, descricao_comeca=""):
    return [
        l for l in lancamentos
        if l["data"] == data and l["descricao"].startswith(descricao_comeca)
    ]


class LancamentosDoMesExemploTest(unittest.TestCase):
    def setUp(self):
        self.ex = ler_extrato(EXEMPLO)

    def test_marco_tem_as_9_linhas_na_ordem_do_arquivo(self):
        marco = lancamentos_do_mes(self.ex, "03/2026")
        self.assertEqual(marco, self.ex[2:11])
        self.assertEqual(len(marco), 9)
        self.assertEqual(marco[0]["data"], datetime.date(2026, 3, 2))
        self.assertEqual(marco[-1]["data"], datetime.date(2026, 3, 20))

    def test_soma_de_marco(self):
        marco = lancamentos_do_mes(self.ex, "03/2026")
        self.assertEqual(sum(l["centavos"] for l in marco), 420330)

    def test_fora_de_marco(self):
        marco = lancamentos_do_mes(self.ex, "03/2026")
        datas = [l["data"] for l in marco]
        self.assertNotIn(datetime.date(2026, 2, 25), datas)
        self.assertNotIn(datetime.date(2026, 2, 27), datas)
        self.assertNotIn(datetime.date(2026, 4, 1), datas)
        self.assertEqual(achar(marco, datetime.date(2026, 2, 27), "FARMACIA"), [])

    def test_estorno_conta_no_mes_do_estorno_com_valor_positivo(self):
        marco = lancamentos_do_mes(self.ex, "03/2026")
        estorno = achar(marco, datetime.date(2026, 3, 4), "ESTORNO")
        self.assertEqual(len(estorno), 1)
        self.assertEqual(estorno[0]["centavos"], 21040)
        # A compra original (fevereiro) não é puxada para março.
        self.assertEqual(achar(marco, datetime.date(2026, 2, 25)), [])

    def test_parcela_so_com_o_valor_da_linha(self):
        marco = lancamentos_do_mes(self.ex, "03/2026")
        parcela = achar(marco, datetime.date(2026, 3, 15), "LOJA CASA BOA")
        self.assertEqual(len(parcela), 1)
        self.assertEqual(parcela[0]["centavos"], -15000)
        junho = lancamentos_do_mes(self.ex, "06/2026")
        self.assertEqual(junho, [])

    def test_ano_conta(self):
        self.assertEqual(lancamentos_do_mes(self.ex, "03/2025"), [])

    def test_lista_vazia(self):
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

    def test_mesmo_mes_de_outro_ano_fica_fora(self):
        lancamentos = [lanc(10, 3, 2025), lanc(10, 3, 2026), lanc(10, 3, 2027)]
        self.assertEqual(
            lancamentos_do_mes(lancamentos, "03/2026"), [lancamentos[1]]
        )

    def test_data_na_descricao_nao_conta(self):
        lancamentos = [lanc(15, 3, 2026, -15000, "LOJA PARC 06/06")]
        self.assertEqual(lancamentos_do_mes(lancamentos, "06/2026"), [])
        self.assertEqual(lancamentos_do_mes(lancamentos, "03/2026"), lancamentos)

    def test_devolve_os_dicts_sem_mudar_valor_nem_sinal(self):
        lancamentos = [lanc(1, 3, 2026, 500), lanc(2, 3, 2026, -500)]
        resultado = lancamentos_do_mes(lancamentos, "03/2026")
        self.assertEqual(resultado, lancamentos)
        self.assertEqual([l["centavos"] for l in resultado], [500, -500])

    def test_mes_invalido(self):
        for mes in ("3/2026", "13/2026", "00/2026", "2026-03", "03/26", "", 3, None):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                lancamentos_do_mes([], mes)

    def test_mes_invalido_extra(self):
        for mes in (" 03/2026", "03/2026 ", "03/20266", "٠٣/٢٠٢٦", b"03/2026"):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                lancamentos_do_mes([], mes)


if __name__ == "__main__":
    unittest.main()
