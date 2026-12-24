import contextlib
import io
import unittest

from relatorio import formatar_reais, linhas_categorias, relatorio_texto


class TestFormatarReais(unittest.TestCase):
    def test_exemplos(self):
        casos = {
            111845: "R$ 1.118,45",
            -1230: "-R$ 12,30",
            0: "R$ 0,00",
            5: "R$ 0,05",
            -1: "-R$ 0,01",
            99: "R$ 0,99",
            100: "R$ 1,00",
            84250: "R$ 842,50",
            100000: "R$ 1.000,00",
            100000000: "R$ 1.000.000,00",
            -123456789: "-R$ 1.234.567,89",
        }
        for centavos, esperado in casos.items():
            with self.subTest(centavos=centavos):
                self.assertEqual(formatar_reais(centavos), esperado)

    def test_recusa_nao_int(self):
        for valor in (12.5, True, "1250", None):
            with self.subTest(valor=valor):
                with self.assertRaises(ValueError):
                    formatar_reais(valor)


class TestLinhasCategorias(unittest.TestCase):
    def test_ordem_alfabetica(self):
        totais = {"mercado": 84250, "transporte": -2390, "lazer": 0, "outros": 15000}
        self.assertEqual(
            linhas_categorias(totais),
            [
                "Lazer: R$ 0,00",
                "Mercado: R$ 842,50",
                "Outros: R$ 150,00",
                "Transporte: -R$ 23,90",
            ],
        )

    def test_nao_altera_totais(self):
        totais = {"transporte": 1, "mercado": 2}
        copia = dict(totais)
        linhas_categorias(totais)
        self.assertEqual(list(totais.items()), list(copia.items()))


class TestRelatorioTexto(unittest.TestCase):
    def test_texto_completo(self):
        totais = {"mercado": 84250, "lazer": 3000}
        self.assertEqual(
            relatorio_texto("11/2026", totais, 87250, 2908),
            "Fecha-mês 11/2026\n"
            "Lazer: R$ 30,00\n"
            "Mercado: R$ 842,50\n"
            "Total: R$ 872,50\n"
            "Média por dia: R$ 29,08",
        )

    def test_totais_vazio(self):
        self.assertEqual(
            relatorio_texto("11/2026", {}, 0, 0),
            "Fecha-mês 11/2026\nSem lançamentos em 11/2026",
        )

    def test_relatorio_nao_calcula(self):
        # Total e média vêm prontos da regra, mesmo sem bater com os totais.
        texto = relatorio_texto("11/2026", {"mercado": 1000}, 999, 7)
        self.assertIn("Total: R$ 9,99", texto.splitlines())
        self.assertIn("Média por dia: R$ 0,07", texto.splitlines())
        self.assertNotIn("Total: R$ 10,00", texto)

    def test_nao_imprime(self):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            relatorio_texto("11/2026", {"mercado": 1000}, 1000, 33)
            relatorio_texto("11/2026", {}, 0, 0)
        self.assertEqual(saida.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
