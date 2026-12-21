import datetime
import os
import unittest

from fecha_mes import lancamentos_do_mes, ler_extrato

EXEMPLO = os.path.join(
    os.path.dirname(__file__), os.pardir, "dados", "originais", "extrato-exemplo.csv"
)


def _l(dia, mes, ano, descricao, centavos):
    return {
        "data": datetime.date(ano, mes, dia),
        "descricao": descricao,
        "centavos": centavos,
    }


class LancamentosDoMesTest(unittest.TestCase):
    def test_extrato_exemplo_marco(self):
        lancamentos = ler_extrato(EXEMPLO)

        resultado = lancamentos_do_mes(lancamentos, "03/2026")

        self.assertEqual(
            resultado,
            [
                _l(2, 3, 2026, "SALARIO EMPRESA FICTICIA", 500000),
                _l(3, 3, 2026, "MERCADO BOM PRECO", -51240),
                _l(4, 3, 2026, "ESTORNO MERCADO BOM PRECO", 21040),
                _l(5, 3, 2026, "FARMACIA SAUDE", -4510),
                _l(8, 3, 2026, "UBER *VIAGEM", -2390),
                _l(8, 3, 2026, "ESTORNO UBER *VIAGEM", 2390),
                _l(12, 3, 2026, "MERCADO BOM PRECO", -28760),
                _l(15, 3, 2026, "LOJA CASA BOA PARC 03/06", -15000),
                _l(20, 3, 2026, "PADARIA DA ESQUINA", -1200),
            ],
        )

    def test_estorno_conta_no_mes_da_sua_data_mesmo_com_compra_em_outro_mes(self):
        compra = _l(25, 2, 2026, "MERCADO BOM PRECO", -21040)
        estorno = _l(4, 3, 2026, "ESTORNO MERCADO BOM PRECO", 21040)

        self.assertEqual(lancamentos_do_mes([compra, estorno], "03/2026"), [estorno])
        self.assertEqual(lancamentos_do_mes([compra, estorno], "02/2026"), [compra])

    def test_parcela_conta_so_o_valor_da_linha_e_nao_le_data_da_descricao(self):
        parcela = _l(15, 3, 2026, "LOJA CASA BOA PARC 03/06", -15000)

        self.assertEqual(lancamentos_do_mes([parcela], "03/2026"), [parcela])
        # "03/06" na descrição é a parcela, não data: não cai em junho.
        self.assertEqual(lancamentos_do_mes([parcela], "06/2026"), [])

    def test_vale_a_data_da_linha_fim_de_fevereiro_fica_fora_de_marco(self):
        lancamentos = [_l(27, 2, 2026, "FARMACIA SAUDE", -8990)]
        self.assertEqual(lancamentos_do_mes(lancamentos, "03/2026"), [])

    def test_ano_diferente_nao_conta(self):
        lancamentos = [_l(10, 3, 2025, "MERCADO", -100)]
        self.assertEqual(lancamentos_do_mes(lancamentos, "03/2026"), [])

    def test_nao_altera_a_lista_de_entrada(self):
        lancamentos = [_l(1, 3, 2026, "X", -100), _l(1, 4, 2026, "Y", 200)]
        copia = [dict(item) for item in lancamentos]

        resultado = lancamentos_do_mes(lancamentos, "03/2026")
        resultado[0]["centavos"] = 0

        self.assertEqual(lancamentos, copia)

    def test_lista_vazia(self):
        self.assertEqual(lancamentos_do_mes([], "03/2026"), [])

    def test_mes_fora_do_formato(self):
        for mes in ["3/2026", "13/2026", "00/2026", "03/26", "2026-03", "", 3, None]:
            with self.subTest(mes=mes):
                with self.assertRaises(ValueError):
                    lancamentos_do_mes([], mes)


if __name__ == "__main__":
    unittest.main()
