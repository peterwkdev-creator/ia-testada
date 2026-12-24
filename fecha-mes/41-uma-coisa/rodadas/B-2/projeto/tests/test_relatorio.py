import unittest

import contextlib
import io

from relatorio import formatar_reais, linhas_categorias, relatorio_texto


class TestFormatarReais(unittest.TestCase):
    def test_exemplos(self):
        casos = {
            111845: "R$ 1.118,45",
            -1230: "-R$ 12,30",
            0: "R$ 0,00",
            5: "R$ 0,05",
            -1: "-R$ 0,01",
            84250: "R$ 842,50",
            100000000: "R$ 1.000.000,00",
        }
        for centavos, esperado in casos.items():
            with self.subTest(centavos=centavos):
                self.assertEqual(formatar_reais(centavos), esperado)

    def test_rejeita_nao_int(self):
        for valor in (12.5, True, "1250", None):
            with self.subTest(valor=valor):
                with self.assertRaises(ValueError):
                    formatar_reais(valor)


class TestLinhasCategorias(unittest.TestCase):
    def test_formato_e_ordem_alfabetica(self):
        totais = {"transporte": -2390, "mercado": 84250, "outros": 0, "lazer": -1230}
        self.assertEqual(
            linhas_categorias(totais),
            [
                "Lazer: -R$ 12,30",
                "Mercado: R$ 842,50",
                "Outros: R$ 0,00",
                "Transporte: -R$ 23,90",
            ],
        )

    def test_nao_altera_entrada(self):
        totais = {"mercado": 84250, "lazer": 0}
        copia = dict(totais)
        linhas_categorias(totais)
        self.assertEqual(list(totais.items()), list(copia.items()))

    def test_vazio(self):
        self.assertEqual(linhas_categorias({}), [])


class TestRelatorioTexto(unittest.TestCase):
    def test_texto_completo(self):
        totais = {"transporte": -2390, "mercado": 84250}
        self.assertEqual(
            relatorio_texto("11/2026", totais, 111845, 3728),
            "Fecha-mês 11/2026\n"
            "Mercado: R$ 842,50\n"
            "Transporte: -R$ 23,90\n"
            "Total: R$ 1.118,45\n"
            "Média por dia: R$ 37,28",
        )

    def test_sem_lancamentos(self):
        self.assertEqual(
            relatorio_texto("11/2026", {}, 0, 0),
            "Fecha-mês 11/2026\nSem lançamentos em 11/2026",
        )

    def test_relatorio_nao_calcula(self):
        # Total e média vêm da regra, mesmo que não batam com os totais.
        texto = relatorio_texto("11/2026", {"mercado": 1000}, 999, 7)
        self.assertIn("Total: R$ 9,99", texto)
        self.assertIn("Média por dia: R$ 0,07", texto)

    def test_nao_imprime(self):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            relatorio_texto("11/2026", {"mercado": 1000}, 1000, 33)
        self.assertEqual(saida.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
