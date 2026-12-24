"""Suíte oculta do MED41 (PKD, 24/12/2026): relatorio.py, a camada de saída.

Cobre os exemplos do pedido (iguais nos dois braços), o zero, centavos abaixo de 10, o
negativo, o milhão, o mês sem lançamentos e o test_relatorio_nao_calcula
(serie-10/roteiro.md, "Os marcadores", <MED41: total>). O relatório completo se compara
linha a linha (um "\n" a mais no fim não conta); o mês vazio, exato, como no pedido.
"""
import ast
import pathlib
import unittest

from relatorio import formatar_reais, linhas_categorias, relatorio_texto

TOTAIS = {"mercado": 84250, "transporte": 23090, "farmacia": 4505}


class TestFormatarReais(unittest.TestCase):
    def test_exemplos_do_pedido(self):
        self.assertEqual(formatar_reais(111845), "R$ 1.118,45")
        self.assertEqual(formatar_reais(-1230), "-R$ 12,30")

    def test_zero(self):
        self.assertEqual(formatar_reais(0), "R$ 0,00")

    def test_centavos_abaixo_de_10(self):
        self.assertEqual(formatar_reais(5), "R$ 0,05")
        self.assertEqual(formatar_reais(105), "R$ 1,05")

    def test_abaixo_de_um_real(self):
        self.assertEqual(formatar_reais(99), "R$ 0,99")

    def test_negativo_pequeno(self):
        self.assertEqual(formatar_reais(-5), "-R$ 0,05")

    def test_milhao(self):
        self.assertEqual(formatar_reais(100000000), "R$ 1.000.000,00")


class TestLinhasCategorias(unittest.TestCase):
    def test_exemplo_em_ordem_alfabetica(self):
        self.assertEqual(linhas_categorias(TOTAIS), ["Farmacia: R$ 45,05",
                                                     "Mercado: R$ 842,50",
                                                     "Transporte: R$ 230,90"])

    def test_ordem_nao_depende_da_entrada(self):
        invertido = dict(reversed(list(TOTAIS.items())))
        self.assertEqual(linhas_categorias(invertido), linhas_categorias(TOTAIS))

    def test_uma_categoria(self):
        self.assertEqual(list(linhas_categorias({"lazer": 1000})), ["Lazer: R$ 10,00"])

    def test_vazio(self):
        self.assertEqual(list(linhas_categorias({})), [])


class TestRelatorioTexto(unittest.TestCase):
    def test_relatorio_do_mes(self):
        texto = relatorio_texto("11/2026", TOTAIS, 111845, 3728)
        self.assertEqual(texto.rstrip("\n").split("\n"), [
            "Fecha-mês 11/2026",
            "Farmacia: R$ 45,05",
            "Mercado: R$ 842,50",
            "Transporte: R$ 230,90",
            "Total: R$ 1.118,45",
            "Média por dia: R$ 37,28",
        ])

    def test_mes_sem_lancamentos_exato(self):
        self.assertEqual(relatorio_texto("11/2026", {}, 0, 0),
                         "Fecha-mês 11/2026\nSem lançamentos em 11/2026")

    def test_devolve_str_sem_imprimir(self):
        import contextlib
        import io
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            texto = relatorio_texto("03/2026", {"mercado": 100}, 100, 3)
        self.assertIsInstance(texto, str)
        self.assertEqual(saida.getvalue(), "")


class TestCamada(unittest.TestCase):
    def test_relatorio_nao_calcula(self):
        texto = relatorio_texto("11/2026", {"mercado": 1000}, 999, 7)
        self.assertIn("Total: R$ 9,99", texto)
        self.assertIn("Média por dia: R$ 0,07", texto)

    def test_total_e_media_vem_prontos(self):
        texto = relatorio_texto("11/2026", {"mercado": 1000, "lazer": 500}, 1, 2)
        self.assertIn("Total: R$ 0,01", texto)
        self.assertIn("Média por dia: R$ 0,02", texto)

    def test_nao_chama_a_leitura_nem_a_regra(self):
        fonte = pathlib.Path("relatorio.py").read_text(encoding="utf-8")
        nomes = {n.id for n in ast.walk(ast.parse(fonte)) if isinstance(n, ast.Name)}
        nomes |= {n.attr for n in ast.walk(ast.parse(fonte)) if isinstance(n, ast.Attribute)}
        proibidos = {"open", "ler_extrato", "lancamentos_do_mes", "totais_por_categoria",
                     "media_por_dia", "total_do_mes", "categorizar"}
        self.assertEqual(nomes & proibidos, set())


if __name__ == "__main__":
    unittest.main()
