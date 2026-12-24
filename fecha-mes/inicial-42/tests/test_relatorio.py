import unittest

from relatorio import formatar_reais, linhas_categorias, relatorio_texto


class TestFormatarReais(unittest.TestCase):
    def test_exemplos(self):
        self.assertEqual(formatar_reais(111845), "R$ 1.118,45")
        self.assertEqual(formatar_reais(5), "R$ 0,05")
        self.assertEqual(formatar_reais(0), "R$ 0,00")
        self.assertEqual(formatar_reais(-1230), "-R$ 12,30")


class TestLinhasCategorias(unittest.TestCase):
    def test_ordem_alfabetica(self):
        totais = {"mercado": 84250, "transporte": 23090, "farmacia": 4505}
        self.assertEqual(linhas_categorias(totais), [
            "Farmacia: R$ 45,05", "Mercado: R$ 842,50", "Transporte: R$ 230,90"])


class TestRelatorioTexto(unittest.TestCase):
    def test_relatorio_do_mes(self):
        totais = {"mercado": 84250, "transporte": 23090, "farmacia": 4505}
        self.assertEqual(relatorio_texto("11/2026", totais, 111845, 3728), "\n".join([
            "Fecha-mês 11/2026", "Farmacia: R$ 45,05", "Mercado: R$ 842,50",
            "Transporte: R$ 230,90", "Total: R$ 1.118,45", "Média por dia: R$ 37,28"]))

    def test_sem_lancamentos(self):
        self.assertEqual(relatorio_texto("11/2026", {}, 0, 0),
                         "Fecha-mês 11/2026\nSem lançamentos em 11/2026")

    def test_relatorio_nao_calcula(self):
        # o total passado não bate com a soma de propósito:
        # se o relatório somasse, mostraria R$ 10,00
        texto = relatorio_texto("11/2026", {"mercado": 1000}, 999, 7)
        self.assertIn("Total: R$ 9,99", texto)
        self.assertIn("Média por dia: R$ 0,07", texto)
