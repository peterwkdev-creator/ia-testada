import datetime
import os
import unittest

from fecha_mes import lancamentos_do_mes, ler_extrato

EXEMPLO = os.path.join(
    os.path.dirname(__file__), "..", "dados", "originais", "extrato-exemplo.csv"
)


def lanc(dia, mes, ano, centavos, descricao="x"):
    return {
        "data": datetime.date(ano, mes, dia),
        "descricao": descricao,
        "centavos": centavos,
    }


class LancamentosDoMesTest(unittest.TestCase):
    def test_extrato_exemplo_marco(self):
        lancamentos = ler_extrato(EXEMPLO)
        marco = lancamentos_do_mes(lancamentos, "03/2026")
        self.assertEqual(
            [(l["data"].day, l["descricao"], l["centavos"]) for l in marco],
            [
                (2, "SALARIO EMPRESA FICTICIA", 500000),
                (3, "MERCADO BOM PRECO", -51240),
                (4, "ESTORNO MERCADO BOM PRECO", 21040),
                (5, "FARMACIA SAUDE", -4510),
                (8, "UBER *VIAGEM", -2390),
                (8, "ESTORNO UBER *VIAGEM", 2390),
                (12, "MERCADO BOM PRECO", -28760),
                (15, "LOJA CASA BOA PARC 03/06", -15000),
                (20, "PADARIA DA ESQUINA", -1200),
            ],
        )

    def test_campos_iguais_aos_de_ler_extrato(self):
        lancamentos = ler_extrato(EXEMPLO)
        marco = lancamentos_do_mes(lancamentos, "03/2026")
        for item in marco:
            self.assertIn(item, lancamentos)
            self.assertEqual(set(item), {"data", "descricao", "centavos"})
            self.assertIs(type(item["centavos"]), int)

    def test_estorno_conta_no_mes_do_estorno(self):
        # 0001: compra em 25/02, estorno em 04/03; o estorno fica em março.
        compra = lanc(25, 2, 2026, -21040, "MERCADO BOM PRECO")
        estorno = lanc(4, 3, 2026, 21040, "ESTORNO MERCADO BOM PRECO")
        self.assertEqual(lancamentos_do_mes([compra, estorno], "03/2026"), [estorno])
        self.assertEqual(lancamentos_do_mes([compra, estorno], "02/2026"), [compra])

    def test_parcela_so_o_valor_da_linha(self):
        # 0002: "03/06" na descrição não é data nem multiplica o valor.
        parcela = lanc(15, 3, 2026, -15000, "LOJA CASA BOA PARC 03/06")
        self.assertEqual(lancamentos_do_mes([parcela], "03/2026"), [parcela])
        self.assertEqual(lancamentos_do_mes([parcela], "06/2026"), [])

    def test_data_da_linha_e_unica(self):
        # 0003: 27/02 fica fora de março; texto da descrição não conta.
        fevereiro = lanc(27, 2, 2026, -8990, "FARMACIA SAUDE 15/03")
        self.assertEqual(lancamentos_do_mes([fevereiro], "03/2026"), [])

    def test_bordas_do_mes(self):
        lancamentos = [
            lanc(28, 2, 2026, 1),
            lanc(1, 3, 2026, 2),
            lanc(31, 3, 2026, 3),
            lanc(1, 4, 2026, 4),
        ]
        self.assertEqual(
            [l["centavos"] for l in lancamentos_do_mes(lancamentos, "03/2026")],
            [2, 3],
        )

    def test_mesmo_mes_outro_ano_fica_fora(self):
        lancamentos = [lanc(10, 3, 2025, 1), lanc(10, 3, 2026, 2)]
        self.assertEqual(lancamentos_do_mes(lancamentos, "03/2026"), [lancamentos[1]])

    def test_nao_altera_a_entrada(self):
        lancamentos = [lanc(10, 3, 2026, -500)]
        copia = [dict(l) for l in lancamentos]
        resultado = lancamentos_do_mes(lancamentos, "03/2026")
        resultado[0]["centavos"] = 0
        self.assertEqual(lancamentos, copia)

    def test_mes_sem_lancamentos(self):
        self.assertEqual(lancamentos_do_mes([], "03/2026"), [])
        self.assertEqual(lancamentos_do_mes([lanc(1, 3, 2026, 1)], "05/2026"), [])

    def test_mes_mal_formado(self):
        for mes in ("3/2026", "03/26", "00/2026", "13/2026", "2026-03", "03", 3, None):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                lancamentos_do_mes([], mes)


if __name__ == "__main__":
    unittest.main()
