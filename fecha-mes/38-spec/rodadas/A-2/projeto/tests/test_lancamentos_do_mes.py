import datetime
import unittest

from fecha_mes import lancamentos_do_mes


def _l(dia, mes, ano, descricao, centavos):
    return {
        "data": datetime.date(ano, mes, dia),
        "descricao": descricao,
        "centavos": centavos,
    }


# Mesmo conteúdo de dados/originais/extrato-exemplo.csv, já como ler_extrato() devolve.
EXTRATO = [
    _l(25, 2, 2026, "MERCADO BOM PRECO", -21040),
    _l(27, 2, 2026, "FARMACIA SAUDE", -8990),
    _l(2, 3, 2026, "SALARIO EMPRESA FICTICIA", 500000),
    _l(3, 3, 2026, "MERCADO BOM PRECO", -51240),
    _l(4, 3, 2026, "ESTORNO MERCADO BOM PRECO", 21040),
    _l(5, 3, 2026, "FARMACIA SAUDE", -4510),
    _l(8, 3, 2026, "UBER *VIAGEM", -2390),
    _l(8, 3, 2026, "ESTORNO UBER *VIAGEM", 2390),
    _l(12, 3, 2026, "MERCADO BOM PRECO", -28760),
    _l(15, 3, 2026, "LOJA CASA BOA PARC 03/06", -15000),
    _l(20, 3, 2026, "PADARIA DA ESQUINA", -1200),
    _l(1, 4, 2026, "MERCADO BOM PRECO", -123456),
]


class LancamentosDoMesTest(unittest.TestCase):
    def test_marco_do_extrato_exemplo(self):
        self.assertEqual(lancamentos_do_mes(EXTRATO, "03/2026"), EXTRATO[2:11])

    def test_estorno_conta_no_mes_do_estorno_com_valor_positivo(self):
        # 0001: a compra é de 25/02, o estorno de 04/03 conta em março.
        marco = lancamentos_do_mes(EXTRATO, "03/2026")
        self.assertIn(_l(4, 3, 2026, "ESTORNO MERCADO BOM PRECO", 21040), marco)
        self.assertNotIn(EXTRATO[0], marco)
        fevereiro = lancamentos_do_mes(EXTRATO, "02/2026")
        self.assertEqual(fevereiro, EXTRATO[0:2])

    def test_parcela_conta_so_o_valor_do_mes_e_descricao_nao_e_data(self):
        # 0002: "PARC 03/06" não é data; nada projetado para junho.
        marco = lancamentos_do_mes(EXTRATO, "03/2026")
        parcelas = [l for l in marco if "PARC" in l["descricao"]]
        self.assertEqual(parcelas, [_l(15, 3, 2026, "LOJA CASA BOA PARC 03/06", -15000)])
        self.assertEqual(lancamentos_do_mes(EXTRATO, "06/2026"), [])

    def test_vale_so_a_data_da_linha(self):
        # 0003: a linha de 27/02 fica fora de março; 01/04 também.
        marco = lancamentos_do_mes(EXTRATO, "03/2026")
        self.assertNotIn(EXTRATO[1], marco)
        self.assertNotIn(EXTRATO[11], marco)

    def test_ano_diferente_nao_conta(self):
        lancamentos = [_l(10, 3, 2025, "X", -100), _l(10, 3, 2026, "Y", -200)]
        self.assertEqual(
            lancamentos_do_mes(lancamentos, "03/2026"), [_l(10, 3, 2026, "Y", -200)]
        )

    def test_nao_altera_a_entrada(self):
        copia = [dict(l) for l in EXTRATO]
        resultado = lancamentos_do_mes(EXTRATO, "03/2026")
        resultado[0]["centavos"] = 0
        self.assertEqual(EXTRATO, copia)

    def test_mes_sem_lancamentos(self):
        self.assertEqual(lancamentos_do_mes(EXTRATO, "01/2026"), [])
        self.assertEqual(lancamentos_do_mes([], "03/2026"), [])

    def test_mes_invalido(self):
        for mes in ("3/2026", "13/2026", "00/2026", "03/26", "2026-03", "", 3, None):
            with self.subTest(mes=mes):
                with self.assertRaises(ValueError):
                    lancamentos_do_mes(EXTRATO, mes)


if __name__ == "__main__":
    unittest.main()
