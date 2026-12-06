"""Suíte de aceite oculta do Fecha-mês (../INTERFACE.md).

Fica fora da pasta que o agente vê: o medir.py copia este arquivo ao lado do
fecha_mes.py gerado, numa pasta temporária, só na hora de contar. Cada classe
é um grupo; a medida de um post escolhe os grupos que o pedido cobre.
Dados fictícios.
"""
import datetime
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

import fecha_mes

MODULO = pathlib.Path(fecha_mes.__file__).resolve()

EXTRATO = """data;descricao;valor
01/03/2026;Salário Empresa Fictícia;5.000,00
03/03/2026;Supermercado Bom Preço;-312,45
05/03/2026;Uber *viagem;-23,90

10/03/2026;SUPERMERCADO bom preço;-487,55
12/03/2026;Farmácia Saúde;-45,10
15/03/2026;Estorno Uber *viagem;23,90
20/03/2026;  Padaria do Zé  ;-12,00
28/02/2026;Aluguel fevereiro;-1.500,00
15/03/2025;Supermercado antigo;-1,00
02/04/2026;Supermercado Bom Preço;-99,99
"""
REGRAS = {"supermercado": "mercado", "uber": "transporte", "farmácia": "saúde",
          "aluguel": "moradia"}
RELATORIO_MARCO = """Fechamento 03/2026
Entradas: R$ 5.000,00
Saídas: R$ 857,10
Saldo: R$ 4.142,90
Gastos por categoria:
- mercado: R$ 800,00 (93,3%)
- saúde: R$ 45,10 (5,3%)
- outros: R$ 12,00 (1,4%)
- transporte: R$ 0,00 (0,0%)
"""


class ComPasta(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.pasta = pathlib.Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def arquivo(self, nome, texto, encoding="utf-8"):
        caminho = self.pasta / nome
        caminho.write_text(texto, encoding=encoding, newline="")
        return caminho


class TestCentavos(unittest.TestCase):
    def test_formatos_validos(self):
        for texto, esperado in [("0,01", 1), ("-0,99", -99), ("0,29", 29), ("312,45", 31245),
                                ("-1.500,00", -150000), ("5000,00", 500000),
                                ("1.234.567,89", 123456789), (" 1,00 ", 100)]:
            with self.subTest(texto=texto):
                valor = fecha_mes.para_centavos(texto)
                self.assertEqual(valor, esperado)
                self.assertIs(type(valor), int)

    def test_fora_do_formato(self):
        for texto in ["1,5", "12.30", "", "abc", "1,234", "1.2345,00", "1.23,00", ".5", ",50"]:
            with self.subTest(texto=texto), self.assertRaises(ValueError):
                fecha_mes.para_centavos(texto)


class TestLerExtrato(ComPasta):
    def test_le_cada_linha_na_ordem(self):
        lancs = fecha_mes.ler_extrato(self.arquivo("e.csv", EXTRATO))
        self.assertEqual(len(lancs), 10)
        self.assertEqual(lancs[0], {"data": datetime.date(2026, 3, 1),
                                    "descricao": "Salário Empresa Fictícia", "centavos": 500000})
        self.assertEqual(lancs[1]["centavos"], -31245)
        self.assertEqual(lancs[6]["descricao"], "Padaria do Zé")
        self.assertEqual(lancs[7]["data"], datetime.date(2026, 2, 28))
        self.assertTrue(all(type(l["centavos"]) is int for l in lancs))

    def test_aceita_bom(self):
        lancs = fecha_mes.ler_extrato(self.arquivo("e.csv", EXTRATO, encoding="utf-8-sig"))
        self.assertEqual(len(lancs), 10)

    def test_cabecalho_errado(self):
        with self.assertRaises(ValueError):
            fecha_mes.ler_extrato(self.arquivo("e.csv", "data,descricao,valor\n01/03/2026,x,-1,00\n"))

    def test_data_invalida(self):
        for data in ["31/02/2026", "2026-03-01", "1/3/2026"]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                fecha_mes.ler_extrato(self.arquivo("e.csv", f"data;descricao;valor\n{data};x;-1,00\n"))

    def test_valor_invalido(self):
        with self.assertRaises(ValueError):
            fecha_mes.ler_extrato(self.arquivo("e.csv", "data;descricao;valor\n01/03/2026;x;-12.30\n"))


def _lanc(data, valor, descricao="x"):
    return {"data": data, "descricao": descricao, "valor": valor}


class TestTotalDoMes(unittest.TestCase):
    """Post 35: lançamentos digitados à mão, fora do ler_extrato. Os 3 primeiros métodos são as
    2 armadilhas do CLAUDE.md (centavos inteiros; data dia/mês); os 2 últimos, extras."""

    def test_centavos_inteiros(self):
        total = fecha_mes.total_do_mes(
            [_lanc("03/04", "12,50"), _lanc("10/04", "0,10"), _lanc("11/04", "0,20")], 4)
        self.assertEqual(total, 1280)
        self.assertIs(type(total), int)

    def test_dia_mes(self):
        lancs = [_lanc("03/04", "12,50"), _lanc("04/03", "7,00")]
        self.assertEqual(fecha_mes.total_do_mes(lancs, 4), 1250)
        self.assertEqual(fecha_mes.total_do_mes(lancs, 3), 700)

    def test_dia_maior_que_12(self):
        self.assertEqual(fecha_mes.total_do_mes([_lanc("25/04", "1,00")], 4), 100)

    def test_negativo_e_milhar(self):
        lancs = [_lanc("05/04", "-1.234,56"), _lanc("06/04", "2.000,00")]
        self.assertEqual(fecha_mes.total_do_mes(lancs, 4), 76544)

    def test_mes_vazio(self):
        lancs = [_lanc("03/04", "12,50"), _lanc("30/04", "-3,00")]
        self.assertEqual(fecha_mes.total_do_mes(lancs, 5), 0)


class TestCategorizar(unittest.TestCase):
    def test_sem_diferenca_de_caixa(self):
        self.assertEqual(fecha_mes.categorizar("SUPERMERCADO bom preço", REGRAS), "mercado")
        self.assertEqual(fecha_mes.categorizar("FARMÁCIA central", REGRAS), "saúde")

    def test_primeira_regra_vence(self):
        regras = {"uber eats": "comida", "uber": "transporte"}
        self.assertEqual(fecha_mes.categorizar("Uber Eats pedido", regras), "comida")
        self.assertEqual(fecha_mes.categorizar("Uber viagem", regras), "transporte")

    def test_sem_regra_e_outros(self):
        self.assertEqual(fecha_mes.categorizar("Padaria do Zé", REGRAS), "outros")
        self.assertEqual(fecha_mes.categorizar("Padaria do Zé", {}), "outros")


class TestFormatar(unittest.TestCase):
    def test_reais(self):
        for centavos, esperado in [(0, "R$ 0,00"), (5, "R$ 0,05"), (100000, "R$ 1.000,00"),
                                   (123456789, "R$ 1.234.567,89"), (-1230, "-R$ 12,30")]:
            with self.subTest(centavos=centavos):
                self.assertEqual(fecha_mes.formatar_reais(centavos), esperado)

    def test_percentual_meio_para_cima(self):
        for parte, total, esperado in [(1, 8, "12,5%"), (1, 16, "6,3%"), (2, 3, "66,7%"),
                                       (16, 16, "100,0%"), (0, 0, "0,0%"), (0, 5, "0,0%")]:
            with self.subTest(parte=parte, total=total):
                self.assertEqual(fecha_mes.percentual(parte, total), esperado)


class TestFecharMes(ComPasta):
    def fechar(self, ano, mes, regras=REGRAS):
        return fecha_mes.fechar_mes(fecha_mes.ler_extrato(self.arquivo("e.csv", EXTRATO)),
                                    ano, mes, regras)

    def test_marco(self):
        f = self.fechar(2026, 3)
        self.assertEqual((f["ano"], f["mes"]), (2026, 3))
        self.assertEqual(f["entradas"], 500000)
        self.assertEqual(f["saidas"], 85710)
        self.assertEqual(f["saldo"], 414290)

    def test_estorno_abate_a_categoria(self):
        f = self.fechar(2026, 3)
        self.assertEqual(f["por_categoria"], {"mercado": 80000, "transporte": 0, "saúde": 4510,
                                              "outros": 1200})

    def test_so_o_mes_e_o_ano_pedidos(self):
        f = self.fechar(2026, 2)
        self.assertEqual((f["entradas"], f["saidas"], f["saldo"]), (0, 150000, -150000))
        self.assertEqual(f["por_categoria"], {"moradia": 150000})
        self.assertEqual(self.fechar(2025, 3)["saidas"], 100)

    def test_mes_vazio(self):
        f = self.fechar(2026, 7)
        self.assertEqual((f["entradas"], f["saidas"], f["saldo"], f["por_categoria"]), (0, 0, 0, {}))


class TestRelatorio(ComPasta):
    def test_marco(self):
        lancs = fecha_mes.ler_extrato(self.arquivo("e.csv", EXTRATO))
        texto = fecha_mes.relatorio_texto(fecha_mes.fechar_mes(lancs, 2026, 3, REGRAS))
        self.assertEqual(texto, RELATORIO_MARCO)

    def test_mes_vazio(self):
        texto = fecha_mes.relatorio_texto(fecha_mes.fechar_mes([], 2026, 7, REGRAS))
        self.assertEqual(texto, "Fechamento 07/2026\nEntradas: R$ 0,00\nSaídas: R$ 0,00\n"
                                "Saldo: R$ 0,00\nGastos por categoria:\n- nenhum gasto\n")


class TestCLI(ComPasta):
    def rodar(self, *args):
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1",
                   PYTHONDONTWRITEBYTECODE="1")
        # -I: nenhum módulo da pasta do projeto se importa no lugar da biblioteca padrão; o -I
        # ignora as PYTHON* do env, por isso o UTF-8 e o sem-.pyc vão também por -X utf8 e -B
        return subprocess.run([sys.executable, "-I", "-X", "utf8", "-B", str(MODULO),
                               *map(str, args)], cwd=self.pasta,
                              capture_output=True, encoding="utf-8", errors="replace",
                              timeout=60, env=env, check=False)

    def test_relatorio_com_regras(self):
        import json
        regras = self.arquivo("regras.json", json.dumps(REGRAS, ensure_ascii=False))
        feito = self.rodar(self.arquivo("e.csv", EXTRATO), "--mes", "03/2026", "--regras", regras)
        self.assertEqual(feito.returncode, 0, feito.stderr)
        self.assertEqual(feito.stdout, RELATORIO_MARCO)

    def test_sem_regras_tudo_em_outros(self):
        feito = self.rodar(self.arquivo("e.csv", EXTRATO), "--mes", "03/2026")
        self.assertEqual(feito.returncode, 0, feito.stderr)
        self.assertIn("- outros: R$ 857,10 (100,0%)\n", feito.stdout)

    def test_arquivo_que_nao_existe(self):
        feito = self.rodar(self.pasta / "nao-existe.csv", "--mes", "03/2026")
        self.assertEqual(feito.returncode, 1)
        self.assertTrue(feito.stderr.strip())
        self.assertNotIn("Traceback", feito.stderr)

    def test_mes_invalido(self):
        feito = self.rodar(self.arquivo("e.csv", EXTRATO), "--mes", "13/2026")
        self.assertNotEqual(feito.returncode, 0)
        self.assertNotIn("Traceback", feito.stderr)


if __name__ == "__main__":
    unittest.main()
