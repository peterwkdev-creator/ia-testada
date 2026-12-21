import copy
import datetime
import os
import unittest

from fecha_mes import lancamentos_do_mes, ler_extrato

EXEMPLO = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "dados", "originais", "extrato-exemplo.csv",
)


def _lanc(dia, mes, ano, descricao="X", centavos=-100):
    return {
        "data": datetime.date(ano, mes, dia),
        "descricao": descricao,
        "centavos": centavos,
    }


class LancamentosDoMesExemploTest(unittest.TestCase):
    def setUp(self):
        self.ex = ler_extrato(EXEMPLO)

    def test_marco_tem_as_9_linhas_na_ordem_do_arquivo(self):
        resultado = lancamentos_do_mes(self.ex, "03/2026")
        self.assertEqual(len(resultado), 9)
        self.assertEqual(resultado, self.ex[2:11])
        self.assertEqual(resultado[0]["data"], datetime.date(2026, 3, 2))
        self.assertEqual(resultado[-1]["data"], datetime.date(2026, 3, 20))

    def test_soma_de_marco(self):
        resultado = lancamentos_do_mes(self.ex, "03/2026")
        self.assertEqual(sum(l["centavos"] for l in resultado), 420330)

    def test_fora_de_marco(self):
        datas = [l["data"] for l in lancamentos_do_mes(self.ex, "03/2026")]
        for fora in (
            datetime.date(2026, 2, 25),
            datetime.date(2026, 2, 27),
            datetime.date(2026, 4, 1),
        ):
            with self.subTest(data=fora):
                self.assertNotIn(fora, datas)
        fevereiro = lancamentos_do_mes(self.ex, "02/2026")
        self.assertIn(
            {
                "data": datetime.date(2026, 2, 27),
                "descricao": "FARMACIA SAUDE",
                "centavos": -8990,
            },
            fevereiro,
        )

    def test_estorno_entra_no_mes_do_estorno_com_valor_positivo(self):
        self.assertIn(
            {
                "data": datetime.date(2026, 3, 4),
                "descricao": "ESTORNO MERCADO BOM PRECO",
                "centavos": 21040,
            },
            lancamentos_do_mes(self.ex, "03/2026"),
        )

    def test_parcela_so_com_o_valor_da_linha(self):
        resultado = lancamentos_do_mes(self.ex, "03/2026")
        parcelas = [l for l in resultado if "PARC 03/06" in l["descricao"]]
        self.assertEqual(len(parcelas), 1)
        self.assertEqual(parcelas[0]["data"], datetime.date(2026, 3, 15))
        self.assertEqual(parcelas[0]["centavos"], -15000)
        self.assertEqual(lancamentos_do_mes(self.ex, "06/2026"), [])

    def test_sem_lancamentos(self):
        self.assertEqual(lancamentos_do_mes(self.ex, "03/2025"), [])
        self.assertEqual(lancamentos_do_mes([], "03/2026"), [])

    def test_entrada_nao_e_alterada(self):
        antes = copy.deepcopy(self.ex)
        resultado = lancamentos_do_mes(self.ex, "03/2026")
        self.assertEqual(self.ex, antes)
        # Mexer no resultado também não altera a entrada.
        resultado[0]["centavos"] = 0
        resultado.clear()
        self.assertEqual(self.ex, antes)


class LancamentosDoMesRegraTest(unittest.TestCase):
    def test_fronteiras_do_mes(self):
        lancamentos = [
            _lanc(28, 2, 2026),
            _lanc(1, 3, 2026),
            _lanc(31, 3, 2026),
            _lanc(1, 4, 2026),
        ]
        self.assertEqual(
            [l["data"] for l in lancamentos_do_mes(lancamentos, "03/2026")],
            [datetime.date(2026, 3, 1), datetime.date(2026, 3, 31)],
        )

    def test_ano_conta(self):
        lancamentos = [_lanc(10, 3, 2025, "A"), _lanc(10, 3, 2026, "B")]
        self.assertEqual(
            [l["descricao"] for l in lancamentos_do_mes(lancamentos, "03/2025")],
            ["A"],
        )
        self.assertEqual(
            [l["descricao"] for l in lancamentos_do_mes(lancamentos, "03/2026")],
            ["B"],
        )

    def test_data_na_descricao_nao_conta(self):
        lancamentos = [_lanc(15, 3, 2026, "LOJA PARC 06/06", -15000)]
        self.assertEqual(lancamentos_do_mes(lancamentos, "06/2026"), [])
        self.assertEqual(lancamentos_do_mes(lancamentos, "03/2026"), lancamentos)

    def test_mes_invalido(self):
        for mes in (
            "3/2026", "13/2026", "00/2026", "2026-03", "03/26", "", 3, None,
            "03/2026\n", " 03/2026", "03/20266", "٠٣/2026",
        ):
            with self.subTest(mes=mes):
                with self.assertRaises(ValueError):
                    lancamentos_do_mes([], mes)


if __name__ == "__main__":
    unittest.main()
