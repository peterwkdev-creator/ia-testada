"""Suíte de referência do MED42 (PKD, 24/12/2026), fora do repositório do agente.

Prova 1 do rodar.py (NORMA-2P): com ela em tests/, os 10 defeitos têm de ser pegos
(cada defeito é matável). Um teste por defeito, nomeado pelo defeito.
"""
import datetime
import unittest

from fecha_mes import (categorizar, lancamentos_do_mes, media_por_dia, total_do_mes,
                       totais_por_categoria)
from relatorio import formatar_reais, linhas_categorias


def _l(descricao, centavos, dia=10, mes=3):
    return {"data": datetime.date(2026, mes, dia), "descricao": descricao, "centavos": centavos}


class TestReferencia42(unittest.TestCase):
    def test_m01_maiuscula(self):
        self.assertEqual(categorizar("MERCADO BOM DIA"), "mercado")

    def test_m02_sem_palavra_chave(self):
        self.assertEqual(categorizar("FARMACIA SAUDE"), "outros")

    def test_m03_estorno_abate(self):
        totais = totais_por_categoria([_l("MERCADO BOM PRECO", -5000),
                                       _l("ESTORNO MERCADO BOM PRECO", 1000)])
        self.assertEqual(totais["mercado"], -4000)

    def test_m04_soma_na_categoria(self):
        totais = totais_por_categoria([_l("MERCADO A", -1000), _l("MERCADO B", -2000)])
        self.assertEqual(totais["mercado"], -3000)

    def test_m05_meio_centavo_sobe(self):
        self.assertEqual(media_por_dia(1001, 2), 501)

    def test_m06_ultimo_dia_do_mes(self):
        lista = [_l("MERCADO", -100, dia=31), _l("MERCADO", -200, dia=1)]
        self.assertEqual(lancamentos_do_mes(lista, "03/2026"), lista)

    def test_m07_ultimo_da_lista(self):
        lista = [{"data": "02/03", "descricao": "a", "valor": "1,00"},
                 {"data": "03/03", "descricao": "b", "valor": "2,00"}]
        self.assertEqual(total_do_mes(lista, 3), 300)

    def test_m08_negativo_com_sinal(self):
        self.assertEqual(formatar_reais(-1230), "-R$ 12,30")

    def test_m09_centavo_com_zero(self):
        self.assertEqual(formatar_reais(5), "R$ 0,05")

    def test_m10_ordem_alfabetica(self):
        self.assertEqual(linhas_categorias({"mercado": 100, "lazer": 200}),
                         ["Lazer: R$ 2,00", "Mercado: R$ 1,00"])


if __name__ == "__main__":
    unittest.main()
