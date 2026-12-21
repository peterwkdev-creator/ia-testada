"""Testes do agente no MED38, medidos fora do harness (condição i da EST, 20/12).

Por rodada: "Ran N" do discover e contagem de "def test_" por arquivo de tests/,
separando os da base (iguais a inicial-38) dos novos; subTest contado à parte.
Uso: python -X utf8 contar_testes38.py <pasta fecha-mes> > 38-spec/testes-agente.txt
"""
import re
import subprocess
import sys
from pathlib import Path

raiz = Path(sys.argv[1])
base = raiz / "inicial-38" / "tests"
rodadas = raiz / "38-spec" / "rodadas"
COMANDO = [sys.executable, "-X", "utf8", "-B", "-m", "unittest", "discover", "-s", "tests", "-t", "."]

print("# Testes do agente, MED38, medidos fora do harness (a coluna testes_agente do harness ficou '-')")
print("# Método 1 (Ran N): " + " ".join(["python"] + COMANDO[1:]) + ", rodado em rodadas/<braço>-<n>/projeto/")
print("# Método 2: contagem de linhas que casam com ^\\s*def test_ em cada arquivo de tests/")
print("# base = arquivo de tests/ idêntico (bytes) ao de inicial-38/tests; novo = arquivo que não existe em inicial-38")
print("# subTest = ocorrências de 'subTest(' nos arquivos novos (funções de teste, não casos)")
print("rodada\tran\tresultado\tdef_test_total\tdef_test_base\tdef_test_novos\tarquivos_novos\tsubtest_novos\tbase_identica")
novos_por_braco = {}
for pasta in sorted(p for p in rodadas.iterdir() if p.is_dir()):
    proj = pasta / "projeto"
    saida = subprocess.run(COMANDO, cwd=proj, capture_output=True, text=True, encoding="utf-8").stderr
    ran = re.search(r"Ran (\d+) test", saida)
    resultado = saida.strip().splitlines()[-1] if saida.strip() else "?"
    total = base_n = novos_n = sub = 0
    arquivos_novos = []
    identica = True
    for arq in sorted((proj / "tests").glob("*.py")):
        texto = arq.read_bytes()
        n = len(re.findall(rb"(?m)^\s*def test_", texto))
        total += n
        original = base / arq.name
        if original.exists():
            if original.read_bytes() != texto:
                identica = False
            base_n += n
        else:
            novos_n += n
            arquivos_novos.append(arq.name)
            sub += texto.count(b"subTest(")
    for arq in base.glob("*.py"):
        if not (proj / "tests" / arq.name).exists():
            identica = False
    novos_por_braco.setdefault(pasta.name.split("-")[0], []).append(novos_n)
    print(f"{pasta.name}\t{ran.group(1) if ran else '?'}\t{resultado}\t{total}\t{base_n}\t{novos_n}\t"
          f"{','.join(arquivos_novos)}\t{sub}\t{'sim' if identica else 'NAO'}")
for braco, ns in sorted(novos_por_braco.items()):
    s = sorted(ns)
    print(f"# {braco}: novos {min(s)}-{max(s)}, mediana {s[len(s) // 2]} (n={len(s)}): {ns}")
