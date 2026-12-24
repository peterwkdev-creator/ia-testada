import copy
import datetime
import os
import unittest

from fecha_mes import lancamentos_do_mes, ler_extrato

EXTRATO = os.path.join(
    os.path.dirname(__file__), "..", "dados", "originais", "extrato-exemplo.csv"
)


def _lanc(dia, mes, ano, descricao="X", centavos=-100):
    return {
        "data": datetime.date(ano, mes, dia),
        "descricao": descricao,
        "centavos": centavos,
    }


class LancamentosDoMesExemploTest(unittest.TestCase):
    def setUp(self):
        self.ex = ler_extrato(EXTRATO)

    def test_marco_traz_as_9_linhas_na_ordem_do_arquivo(self):
        marco = lancamentos_do_mes(self.ex, "03/2026")
        self.assertEqual(len(marco), 9)
        self.assertEqual(marco, self.ex[2:11])
        self.assertEqual(marco[0]["data"], datetime.date(2026, 3, 2))
        self.assertEqual(marco[-1]["data"], datetime.date(2026, 3, 20))

    def test_soma_de_marco(self):
        marco = lancamentos_do_mes(self.ex, "03/2026")
        self.assertEqual(sum(l["centavos"] for l in marco), 420330)

    def test_outros_meses_ficam_fora_de_marco(self):
        datas = {l["data"] for l in lancamentos_do_mes(self.ex, "03/2026")}
        self.assertNotIn(datetime.date(2026, 2, 25), datas)
        self.assertNotIn(datetime.date(2026, 2, 27), datas)
        self.assertNotIn(datetime.date(2026, 4, 1), datas)

    def test_estorno_conta_no_mes_do_estorno_com_valor_positivo(self):
        marco = lancamentos_do_mes(self.ex, "03/2026")
        estorno = [
            l for l in marco
            if l["data"] == datetime.date(2026, 3, 4)
            and l["descricao"] == "ESTORNO MERCADO BOM PRECO"
        ]
        self.assertEqual(len(estorno), 1)
        self.assertEqual(estorno[0]["centavos"], 21040)

    def test_parcela_entra_so_com_o_valor_da_linha(self):
        marco = lancamentos_do_mes(self.ex, "03/2026")
        parcela = [l for l in marco if l["descricao"] == "LOJA CASA BOA PARC 03/06"]
        self.assertEqual(len(parcela), 1)
        self.assertEqual(parcela[0]["data"], datetime.date(2026, 3, 15))
        self.assertEqual(parcela[0]["centavos"], -15000)

    def test_parcela_nao_aparece_no_mes_do_texto(self):
        junho = lancamentos_do_mes(self.ex, "06/2026")
        self.assertEqual(junho, [])

    def test_ano_conta(self):
        self.assertEqual(lancamentos_do_mes(self.ex, "03/2025"), [])

    def test_fevereiro_e_abril(self):
        fev = lancamentos_do_mes(self.ex, "02/2026")
        self.assertEqual(fev, self.ex[0:2])
        abr = lancamentos_do_mes(self.ex, "04/2026")
        self.assertEqual(abr, self.ex[11:12])

    def test_nao_altera_a_lista_recebida(self):
        antes = copy.deepcopy(self.ex)
        lancamentos_do_mes(self.ex, "03/2026")
        self.assertEqual(self.ex, antes)


class LancamentosDoMesRegraTest(unittest.TestCase):
    def test_lista_vazia(self):
        self.assertEqual(lancamentos_do_mes([], "03/2026"), [])

    def test_fronteira_do_mes(self):
        entrada = [
            _lanc(28, 2, 2026),
            _lanc(1, 3, 2026),
            _lanc(31, 3, 2026),
            _lanc(1, 4, 2026),
        ]
        self.assertEqual(
            lancamentos_do_mes(entrada, "03/2026"), [entrada[1], entrada[2]]
        )

    def test_mesmo_mes_de_outro_ano_fica_fora(self):
        entrada = [_lanc(10, 3, 2025), _lanc(10, 3, 2026), _lanc(10, 3, 2027)]
        self.assertEqual(lancamentos_do_mes(entrada, "03/2026"), [entrada[1]])

    def test_data_no_texto_da_descricao_nao_conta(self):
        entrada = [_lanc(15, 3, 2026, "LOJA PARC 06/2026", -15000)]
        self.assertEqual(lancamentos_do_mes(entrada, "06/2026"), [])
        self.assertEqual(lancamentos_do_mes(entrada, "03/2026"), entrada)

    def test_valor_e_sinal_intactos(self):
        entrada = [
            _lanc(5, 3, 2026, "ESTORNO COMPRA", 21040),
            _lanc(6, 3, 2026, "COMPRA", -1),
            _lanc(7, 3, 2026, "ZERO", 0),
        ]
        saida = lancamentos_do_mes(entrada, "03/2026")
        self.assertEqual([l["centavos"] for l in saida], [21040, -1, 0])

    def test_nao_altera_a_lista_recebida(self):
        entrada = [_lanc(1, 2, 2026), _lanc(1, 3, 2026)]
        antes = copy.deepcopy(entrada)
        saida = lancamentos_do_mes(entrada, "03/2026")
        self.assertEqual(entrada, antes)
        self.assertIsNot(saida, entrada)

    def test_mes_invalido(self):
        for mes in (
            "3/2026", "13/2026", "00/2026", "2026-03", "03/26", "", 3, None,
            "03/2026 ", " 03/2026", "03/2026\n", "03-2026", "03/20266",
            "０３/２０２６", b"03/2026", 3.0,
        ):
            with self.subTest(mes=mes):
                with self.assertRaises(ValueError):
                    lancamentos_do_mes([], mes)

    def test_mes_valido_de_janeiro_a_dezembro(self):
        for numero in range(1, 13):
            mes = f"{numero:02d}/2026"
            with self.subTest(mes=mes):
                entrada = [_lanc(1, numero, 2026)]
                self.assertEqual(lancamentos_do_mes(entrada, mes), entrada)


if __name__ == "__main__":
    unittest.main()
