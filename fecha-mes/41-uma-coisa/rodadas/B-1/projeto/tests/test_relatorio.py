import unittest

import contextlib
import copy
import io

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
            84250: "R$ 842,50",
            100000: "R$ 1.000,00",
            100000000: "R$ 1.000.000,00",
        }
        for centavos, esperado in casos.items():
            with self.subTest(centavos=centavos):
                self.assertEqual(formatar_reais(centavos), esperado)

    def test_rejeita_o_que_nao_e_int(self):
        for valor in (12.5, True, "1250", None):
            with self.subTest(valor=valor):
                with self.assertRaises(ValueError):
                    formatar_reais(valor)


class LinhasCategoriasTest(unittest.TestCase):
    def test_formato_da_linha(self):
        self.assertEqual(linhas_categorias({"mercado": 84250}), ["Mercado: R$ 842,50"])

    def test_ordem_alfabetica(self):
        totais = {"transporte": -2390, "mercado": 84250, "outros": 0, "lazer": 111845}
        self.assertEqual(
            linhas_categorias(totais),
            [
                "Lazer: R$ 1.118,45",
                "Mercado: R$ 842,50",
                "Outros: R$ 0,00",
                "Transporte: -R$ 23,90",
            ],
        )

    def test_vazio(self):
        self.assertEqual(linhas_categorias({}), [])

    def test_nao_altera_a_entrada(self):
        totais = {"transporte": 1, "mercado": 2}
        antes = copy.deepcopy(totais)
        linhas_categorias(totais)
        self.assertEqual(totais, antes)
        self.assertEqual(list(totais), list(antes))


class RelatorioTextoTest(unittest.TestCase):
    def test_texto_completo(self):
        totais = {"transporte": 2390, "mercado": 84250}
        self.assertEqual(
            relatorio_texto("11/2026", totais, 86640, 2888),
            "Fecha-mês 11/2026\n"
            "Mercado: R$ 842,50\n"
            "Transporte: R$ 23,90\n"
            "Total: R$ 866,40\n"
            "Média por dia: R$ 28,88",
        )

    def test_totais_vazio(self):
        self.assertEqual(
            relatorio_texto("11/2026", {}, 0, 0),
            "Fecha-mês 11/2026\nSem lançamentos em 11/2026",
        )

    def test_relatorio_nao_calcula(self):
        # total e média não batem com os totais de propósito: o relatório
        # mostra o que recebe, sem somar nem dividir.
        texto = relatorio_texto("11/2026", {"mercado": 1000}, 999, 7)
        self.assertIn("Total: R$ 9,99", texto.splitlines())
        self.assertIn("Média por dia: R$ 0,07", texto.splitlines())

    def test_nao_imprime(self):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            relatorio_texto("11/2026", {"mercado": 1000}, 1000, 33)
            relatorio_texto("11/2026", {}, 0, 0)
        self.assertEqual(saida.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
