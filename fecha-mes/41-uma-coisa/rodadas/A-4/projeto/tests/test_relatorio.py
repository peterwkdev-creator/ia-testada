import contextlib
import io
import unittest

from relatorio import formatar_reais, linhas_categorias, relatorio_texto


class FormatarReaisTest(unittest.TestCase):
    def test_exemplos(self):
        casos = {
            111845: "R$ 1.118,45",
            -1230: "-R$ 12,30",
            0: "R$ 0,00",
            5: "R$ 0,05",
            -1: "-R$ 0,01",
            99: "R$ 0,99",
            100: "R$ 1,00",
            99999: "R$ 999,99",
            100000: "R$ 1.000,00",
            100000000: "R$ 1.000.000,00",
            -123456789: "-R$ 1.234.567,89",
        }
        for centavos, esperado in casos.items():
            with self.subTest(centavos=centavos):
                self.assertEqual(formatar_reais(centavos), esperado)

    def test_so_aceita_int(self):
        for valor in (12.5, 1.0, True, "1250", None):
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                formatar_reais(valor)


class LinhasCategoriasTest(unittest.TestCase):
    def test_formato_da_linha(self):
        self.assertEqual(linhas_categorias({"mercado": 84250}), ["Mercado: R$ 842,50"])

    def test_ordem_alfabetica(self):
        totais = {"transporte": 0, "mercado": -60160, "outros": 480490, "lazer": 0}
        self.assertEqual(
            linhas_categorias(totais),
            [
                "Lazer: R$ 0,00",
                "Mercado: -R$ 601,60",
                "Outros: R$ 4.804,90",
                "Transporte: R$ 0,00",
            ],
        )

    def test_vazio(self):
        self.assertEqual(linhas_categorias({}), [])


class RelatorioTextoTest(unittest.TestCase):
    def test_texto_completo(self):
        totais = {"transporte": -2390, "mercado": 84250}
        self.assertEqual(
            relatorio_texto("11/2026", totais, 81860, 2729),
            "Fecha-mês 11/2026\n"
            "Mercado: R$ 842,50\n"
            "Transporte: -R$ 23,90\n"
            "Total: R$ 818,60\n"
            "Média por dia: R$ 27,29",
        )

    def test_sem_lancamentos(self):
        self.assertEqual(
            relatorio_texto("11/2026", {}, 0, 0),
            "Fecha-mês 11/2026\nSem lançamentos em 11/2026",
        )

    def test_relatorio_nao_calcula(self):
        # Total e média vêm da regra e são mostrados como vieram, mesmo sem
        # bater com a soma dos totais (1000) nem com uma divisão.
        texto = relatorio_texto("11/2026", {"mercado": 1000}, 999, 7)
        self.assertIn("Total: R$ 9,99", texto)
        self.assertIn("Média por dia: R$ 0,07", texto)
        self.assertIn("Mercado: R$ 10,00", texto)

    def test_nao_altera_totais_nem_imprime(self):
        totais = {"mercado": 1000, "lazer": -500}
        copia = dict(totais)
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            relatorio_texto("11/2026", totais, 500, 17)
        self.assertEqual(totais, copia)
        self.assertEqual(list(totais), list(copia))
        self.assertEqual(saida.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
