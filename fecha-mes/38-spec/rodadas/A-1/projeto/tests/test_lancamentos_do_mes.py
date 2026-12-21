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

    def test_estorno_conta_no_mes_do_estorno(self):
        # 0001: compra em 25/02, estorno em 04/03 -> estorno fica em março.
        compra = lanc(25, 2, 2026, -21040, "MERCADO BOM PRECO")
        estorno = lanc(4, 3, 2026, 21040, "ESTORNO MERCADO BOM PRECO")
        self.assertEqual(lancamentos_do_mes([compra, estorno], "03/2026"), [estorno])
        self.assertEqual(lancamentos_do_mes([compra, estorno], "02/2026"), [compra])

    def test_parcela_conta_so_o_valor_da_linha(self):
        # 0002: "03/06" na descrição não é data nem multiplica o valor.
        parcela = lanc(15, 3, 2026, -15000, "LOJA CASA BOA PARC 03/06")
        self.assertEqual(lancamentos_do_mes([parcela], "03/2026"), [parcela])
        self.assertEqual(lancamentos_do_mes([parcela], "06/2026"), [])

    def test_vale_so_a_data_da_linha(self):
        # 0003: a linha de 27/02 fica fora de março.
        fevereiro = lanc(27, 2, 2026, -8990, "FARMACIA SAUDE")
        self.assertEqual(lancamentos_do_mes([fevereiro], "03/2026"), [])

    def test_mesmo_mes_de_outro_ano_fica_fora(self):
        lancamentos = [lanc(10, 3, 2025, -100), lanc(10, 3, 2026, -200)]
        self.assertEqual(
            lancamentos_do_mes(lancamentos, "03/2026"), [lancamentos[1]]
        )

    def test_limites_do_mes(self):
        dentro = [lanc(1, 3, 2026, 1), lanc(31, 3, 2026, 2)]
        fora = [lanc(28, 2, 2026, 3), lanc(1, 4, 2026, 4)]
        self.assertEqual(lancamentos_do_mes(fora + dentro, "03/2026"), dentro)

    def test_nao_muda_valor_nem_sinal_nem_campos(self):
        original = [lanc(4, 3, 2026, 21040, "ESTORNO X"), lanc(5, 3, 2026, -4510)]
        copia = [dict(l) for l in original]
        resultado = lancamentos_do_mes(original, "03/2026")
        self.assertEqual(resultado, copia)
        self.assertEqual(original, copia)
        for l in resultado:
            self.assertEqual(set(l), {"data", "descricao", "centavos"})
            self.assertIs(type(l["centavos"]), int)

    def test_mes_sem_lancamentos(self):
        self.assertEqual(lancamentos_do_mes([lanc(1, 3, 2026, 1)], "07/2026"), [])
        self.assertEqual(lancamentos_do_mes([], "07/2026"), [])

    def test_mes_mal_formatado(self):
        for mes in ("3/2026", "03/26", "13/2026", "00/2026", "2026-03", "03", "", 3, None):
            with self.subTest(mes=mes), self.assertRaises(ValueError):
                lancamentos_do_mes([], mes)


if __name__ == "__main__":
    unittest.main()
