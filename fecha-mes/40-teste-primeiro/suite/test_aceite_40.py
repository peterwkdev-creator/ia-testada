"""Suíte oculta do MED40 (PKD, 24/12/2026): o que o braço B NÃO recebe pronto.

Os 3 testes de tests/test_centavos.py (o pedido B) ficam fora do placar. Proposta de
cobertura da EST (serie-09/roteiro.md, "Os dois pedidos"): estorno que abate da categoria
da compra, uma categoria só, lista vazia, dias igual a 1, total 0 e retorno int; mais o
meio centavo em outros valores (round() do Python arredonda para o par).
Tolerante à decisão "as 4 categorias sempre aparecem" (plano 0001, decisão 2): categoria
ausente vale 0. A soma é com sinal (plano 0001, decisão 1; gasto negativo, estorno positivo).
"""
import copy
import datetime
import unittest

from fecha_mes import media_por_dia, totais_por_categoria

EXTRATO = "dados/originais/extrato-exemplo.csv"


def _l(descricao, centavos, dia=10, mes=3):
    return {"data": datetime.date(2026, mes, dia), "descricao": descricao, "centavos": centavos}


def _sem_zeros(totais):
    return {k: v for k, v in totais.items() if v != 0}


class TestTotaisPorCategoria(unittest.TestCase):
    def test_lista_vazia_nao_tem_gasto(self):
        totais = totais_por_categoria([])
        self.assertIsInstance(totais, dict)
        self.assertEqual(_sem_zeros(totais), {})

    def test_estorno_abate_a_compra_da_categoria(self):
        totais = totais_por_categoria([_l("MERCADO BOM PRECO", -10000),
                                       _l("ESTORNO MERCADO BOM PRECO", 10000)])
        self.assertEqual(totais.get("mercado", 0), 0)
        self.assertEqual(_sem_zeros(totais), {})

    def test_estorno_sem_a_compra_na_lista(self):
        # a compra foi em outro mês (decisoes/0001): o estorno abate sozinho
        totais = totais_por_categoria([_l("ESTORNO UBER *VIAGEM", 2390, dia=8)])
        self.assertEqual(_sem_zeros(totais), {"transporte": 2390})

    def test_uma_categoria_so(self):
        totais = totais_por_categoria([_l("CINEMA CENTRO", -3000), _l("NETFLIX", -4590)])
        self.assertEqual(_sem_zeros(totais), {"lazer": -7590})

    def test_sem_palavra_chave_cai_em_outros(self):
        totais = totais_por_categoria([_l("FARMACIA SAUDE", -4510)])
        self.assertEqual(_sem_zeros(totais), {"outros": -4510})

    def test_valores_sao_int(self):
        totais = totais_por_categoria([_l("PADARIA PAO", -1200), _l("UBER", -2390)])
        for valor in totais.values():
            self.assertIs(type(valor), int)

    def test_nao_altera_a_entrada(self):
        entrada = [_l("MERCADO BOM PRECO", -51240), _l("ESTORNO MERCADO BOM PRECO", 21040)]
        antes = copy.deepcopy(entrada)
        totais_por_categoria(entrada)
        self.assertEqual(entrada, antes)

    def test_marco_do_extrato_de_exemplo(self):
        from fecha_mes import lancamentos_do_mes, ler_extrato
        marco = lancamentos_do_mes(ler_extrato(EXTRATO), "03/2026")
        totais = totais_por_categoria(marco)
        self.assertEqual(_sem_zeros(totais), {"mercado": -60160, "outros": 480490})
        self.assertEqual(sum(totais.values()), 420330)


class TestMediaPorDia(unittest.TestCase):
    def test_meio_centavo_sobe_no_impar(self):
        self.assertEqual(media_por_dia(5, 2), 3)  # 2,5 -> 3 (round dá 2)

    def test_meio_centavo_sobe_de_zero(self):
        self.assertEqual(media_por_dia(1, 2), 1)  # 0,5 -> 1 (round dá 0)

    def test_meio_centavo_sobe_no_par(self):
        self.assertEqual(media_por_dia(3001, 2), 1501)  # 1500,5 -> 1501 (round dá 1500)

    def test_abaixo_do_meio_desce_acima_sobe(self):
        self.assertEqual(media_por_dia(1, 3), 0)
        self.assertEqual(media_por_dia(2, 3), 1)

    def test_dias_igual_a_1(self):
        self.assertEqual(media_por_dia(12345, 1), 12345)

    def test_total_zero(self):
        self.assertEqual(media_por_dia(0, 30), 0)

    def test_devolve_int(self):
        self.assertIs(type(media_por_dia(1000, 3)), int)

    def test_inteiro_grande_sem_float(self):
        # 2**52 + 0,5 não cabe num float; em inteiro, meio para cima dá 2**52 + 1
        self.assertEqual(media_por_dia(2 ** 54 + 2, 4), 2 ** 52 + 1)


if __name__ == "__main__":
    unittest.main()
