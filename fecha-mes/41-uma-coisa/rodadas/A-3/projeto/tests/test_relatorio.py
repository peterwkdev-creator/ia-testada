import contextlib
import io
import unittest

from fecha_mes import para_centavos
from relatorio import formatar_reais, linhas_categorias, relatorio_texto


class FormatarReaisTest(unittest.TestCase):
    def test_exemplos(self):
        casos = {
            111845: "R$ 1.118,45",
            -1230: "-R$ 12,30",
            0: "R$ 0,00",
            5: "R$ 0,05",
            -1: "-R$ 0,01",
            84250: "R$ 842,50",
            100000000: "R$ 1.000.000,00",
            -123456789: "-R$ 1.234.567,89",
        }
        for centavos, esperado in casos.items():
            with self.subTest(centavos=centavos):
                self.assertEqual(formatar_reais(centavos), esperado)

    def test_ida_e_volta_com_para_centavos(self):
        for n in [*range(-2000, 2001, 7), 99999, 100000, -100000, 123456789]:
            with self.subTest(n=n):
                texto = formatar_reais(n).replace("R$ ", "")
                self.assertEqual(para_centavos(texto), n)

    def test_recusa_nao_int(self):
        for valor in (12.5, 1.0, True, "1250", None):
            with self.subTest(valor=valor):
                with self.assertRaises(ValueError):
                    formatar_reais(valor)


class LinhasCategoriasTest(unittest.TestCase):
    def test_ordem_alfabetica(self):
        totais = {"transporte": -2390, "mercado": 84250, "outros": 0, "lazer": -1500}
        self.assertEqual(
            linhas_categorias(totais),
            [
                "Lazer: -R$ 15,00",
                "Mercado: R$ 842,50",
                "Outros: R$ 0,00",
                "Transporte: -R$ 23,90",
            ],
        )

    def test_vazio(self):
        self.assertEqual(linhas_categorias({}), [])

    def test_nao_altera_entrada(self):
        totais = {"outros": 1, "mercado": 2}
        copia = dict(totais)
        linhas_categorias(totais)
        self.assertEqual(totais, copia)
        self.assertEqual(list(totais), list(copia))


class RelatorioTextoTest(unittest.TestCase):
    def test_texto_completo(self):
        totais = {"outros": 480490, "mercado": -60160, "transporte": 0, "lazer": 0}
        self.assertEqual(
            relatorio_texto("11/2026", totais, 420330, 14011),
            "Fecha-mês 11/2026\n"
            "Lazer: R$ 0,00\n"
            "Mercado: -R$ 601,60\n"
            "Outros: R$ 4.804,90\n"
            "Transporte: R$ 0,00\n"
            "Total: R$ 4.203,30\n"
            "Média por dia: R$ 140,11",
        )

    def test_sem_lancamentos(self):
        self.assertEqual(
            relatorio_texto("11/2026", {}, 0, 0),
            "Fecha-mês 11/2026\nSem lançamentos em 11/2026",
        )

    def test_relatorio_nao_calcula(self):
        # Total e média vêm da regra, mesmo que não batam com os totais.
        texto = relatorio_texto("11/2026", {"mercado": 1000}, 999, 7)
        linhas = texto.split("\n")
        self.assertIn("Mercado: R$ 10,00", linhas)
        self.assertIn("Total: R$ 9,99", linhas)
        self.assertIn("Média por dia: R$ 0,07", linhas)

    def test_nao_imprime(self):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            relatorio_texto("11/2026", {"mercado": 1000}, 1000, 33)
            relatorio_texto("11/2026", {}, 0, 0)
        self.assertEqual(saida.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
