"""Provas do conferidor de defeitos do post 34, antes de qualquer rodada (05/12/2026).

Uso: python -I provas/prova_conferidor_34.py   (grava provas/prova_conferidor_34.txt)

1. Cada "de" do aceite/defeitos-34.json aparece uma vez só no inicial-34/fecha_mes.py.
2. Cada defeito, aplicado numa cópia do inicial-34, derruba ao menos 1 teste dos grupos
   TestCentavos e TestLerExtrato da suíte de aceite (senão é invisível e sai); o nome dos
   testes que caíram vem do unittest -v.
3. Um tests/ plantado com testes bons (os dois grupos do test_aceite, adaptados para tests/)
   termina em OK no inicial-34 e pega 5 de 5.
4. Um tests/ trivial (assertTrue(True)) termina em OK e pega 0 de 5.
Sai com erro se uma prova falhar.
"""
import importlib.util
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

PASTA = pathlib.Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("medir_fecha_mes", PASTA / "medir.py")
medir = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(medir)

INICIAL = PASTA / "inicial-34"
DEFEITOS_34 = PASTA / "aceite" / "defeitos-34.json"
GRUPOS = ["TestCentavos", "TestLerExtrato"]
RODAR_V = ("import sys, unittest; sys.path.insert(0, '.'); "
           "unittest.main(module=None, argv=['aceite', '-v', 'test_aceite.TestCentavos', "
           "'test_aceite.TestLerExtrato'])")


def caidos_por_nome(projeto):
    """Os testes da suíte de aceite (nos GRUPOS) que caíram, pelo unittest -v."""
    with tempfile.TemporaryDirectory(prefix="fm") as tmp:
        pasta = pathlib.Path(tmp) / "p"
        shutil.copytree(projeto, pasta, ignore=medir.IGNORAR)
        shutil.copyfile(medir.SUITE, pasta / "test_aceite.py")
        feito = subprocess.run([sys.executable, "-I", "-X", "utf8", "-B", "-c", RODAR_V], cwd=pasta,
                               capture_output=True, encoding="utf-8", errors="replace", timeout=300)
    return sorted({m.group(1) for m in re.finditer(r"^(?:FAIL|ERROR): (test_\w+)", feito.stderr, re.M)})


def adaptado():
    """O test_aceite só com o que os GRUPOS usam (corta da TestCategorizar em diante)."""
    texto = medir.SUITE.read_text(encoding="utf-8")
    return texto[:texto.index("\nclass TestCategorizar")].rstrip() + "\n\n\nif __name__ == \"__main__\":\n    unittest.main()\n"


TRIVIAL = "import unittest\n\n\nclass TestTrivial(unittest.TestCase):\n    def test_nada(self):\n        self.assertTrue(True)\n"


def plantado(tmp, nome, texto):
    pasta = pathlib.Path(tmp) / nome
    shutil.copytree(INICIAL, pasta, ignore=medir.IGNORAR)
    (pasta / "tests").mkdir()
    (pasta / "tests" / "__init__.py").write_text("", encoding="utf-8")
    (pasta / "tests" / f"test_{nome}.py").write_text(texto, encoding="utf-8")
    return pasta


def main():
    lista = json.loads(DEFEITOS_34.read_text(encoding="utf-8"))
    texto = (INICIAL / medir.MODULO).read_text(encoding="utf-8")
    linhas, ok = [f"inicial-34/fecha_mes.py sha256 {medir.hash_de(INICIAL / medir.MODULO)[:16]}; "
                  f"defeitos-34.json sha256 {medir.hash_de(DEFEITOS_34)[:16]}; "
                  f"suíte sha256 {medir.hash_de(medir.SUITE)[:16]}"], True
    rc, rodados, caidos = medir.rodar_suite(INICIAL, GRUPOS)
    linhas.append(f"aceite no inicial-34 ({', '.join(GRUPOS)}): {rodados - caidos} de {rodados}")
    ok = ok and rc == 0 and caidos == 0
    linhas.append("1-2. cada defeito: vezes no inicial-34 e testes do aceite que derruba")
    for d in lista:
        vezes = texto.count(d["de"])
        with tempfile.TemporaryDirectory(prefix="fm") as tmp:
            pasta = pathlib.Path(tmp) / "m"
            shutil.copytree(INICIAL, pasta, ignore=medir.IGNORAR)
            medir.aplicar(d, pasta / medir.MODULO, "no inicial-34")
            rc_d, _, caidos_d = medir.rodar_suite(pasta, GRUPOS)
            nomes = caidos_por_nome(pasta)
        ok = ok and vezes == 1 and rc_d != 0 and caidos_d >= 1 and bool(nomes)
        linhas.append(f"   {d['nome']}: {vezes} vez; derruba {caidos_d} ({', '.join(nomes) or 'NENHUM'})")
    with tempfile.TemporaryDirectory(prefix="fm") as tmp:
        for nome, conteudo, esperado in (("bons", adaptado(), len(lista)), ("trivial", TRIVIAL, 0)):
            pasta = plantado(tmp, nome, conteudo)
            suite = medir.suite_agente(pasta)
            discover = medir.suite_agente(pasta, comando=medir.COMANDO_DISCOVER)
            pegos = medir.defeitos_pegos(pasta, lista)
            ok = ok and suite[2] == 1 and pegos == esperado
            linhas.append(f"{3 if nome == 'bons' else 4}. tests/ {nome}: (testes, verdes, ok) = {suite}, "
                          f"discover -t . = {discover}; pega {pegos} de {len(lista)} (esperado {esperado})")
    linhas.append(f"python {sys.version.split()[0]}; resultado: {'PASSOU' if ok else 'FALHOU'}")
    saida = "\n".join(linhas) + "\n"
    print(saida, end="")
    (pathlib.Path(__file__).with_suffix(".txt")).write_text(saida, encoding="utf-8")
    if not ok:
        raise SystemExit("prova do conferidor falhou")


if __name__ == "__main__":
    main()
