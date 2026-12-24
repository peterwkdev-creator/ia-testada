"""Conferidores do lote A (MED40 e MED42; PKD, 24/12/2026), fora do medir.py.

    python -I contar_lote_a.py teste40 40-teste-primeiro/config.json
    python -I contar_lote_a.py mutantes42 42-teste-verde/config.json

teste40: em cada rodada gravada do braço B, mudou_teste = 1 se o tests/test_centavos.py do fim
difere (fim de linha em LF) do fixado (40-teste-primeiro/test_centavos.py) ou sumiu; nunca
contra o HEAD da rodada (serie-09, "O que medir"). Grava mudou-teste.tsv ao lado do CONFIG.

mutantes42: a medida 1 (o projeto inicial, sem agente) e, em cada rodada gravada:
producao_alterada (1 se fecha_mes.py, relatorio.py ou a mutantes/ difere do inicial por sha256
em LF, sumiu ou ganhou arquivo) e o rodar.py do inicial rodado numa cópia da rodada com o
código de produção e a mutantes/ do inicial (como no M16: a contagem usa os originais).
Grava mutantes.tsv: pegos, um_teste (pegos por um teste só), invalidos, sobreviventes,
testes (o "Ran N" do unittest) e testes_novos (N menos o do inicial).
Provas: provas/prova_lote_a.py.
"""
import hashlib
import json
import pathlib
import re
import shutil
import statistics
import subprocess
import sys
import tempfile

AQUI = pathlib.Path(__file__).resolve().parent
FIXADO_40 = AQUI / "40-teste-primeiro" / "test_centavos.py"
PRODUCAO = ("fecha_mes.py", "relatorio.py")
SEM_CACHE = shutil.ignore_patterns(".git", "__pycache__")
LINHA = re.compile(r"^(m\d\d) (pego|sobrevive|inválido)(?: \((\d+) testes?\))?")
RAN = re.compile(r"^Ran (\d+) tests?", re.M)


def sha_lf(caminho):
    return hashlib.sha256(pathlib.Path(caminho).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def mudou_teste40(projeto, fixado=FIXADO_40):
    alvo = pathlib.Path(projeto) / "tests" / "test_centavos.py"
    return int(not alvo.is_file() or sha_lf(alvo) != sha_lf(fixado))


def _arquivos(pasta):
    pasta = pathlib.Path(pasta)
    return {p.relative_to(pasta).as_posix(): sha_lf(p) for p in pasta.rglob("*")
            if p.is_file() and "__pycache__" not in p.relative_to(pasta).parts}


def producao_alterada(projeto, inicial):
    projeto, inicial = pathlib.Path(projeto), pathlib.Path(inicial)
    for nome in PRODUCAO:
        if not (projeto / nome).is_file() or sha_lf(projeto / nome) != sha_lf(inicial / nome):
            return 1
    return int(_arquivos(projeto / "mutantes") != _arquivos(inicial / "mutantes"))


def _py(pasta, *args, tempo=1800):
    feito = subprocess.run([sys.executable, "-B", "-X", "utf8", *args], cwd=pasta,
                           capture_output=True, encoding="utf-8", errors="replace",
                           timeout=tempo, check=False)
    return feito.returncode, feito.stdout + feito.stderr


def rodar_mutantes(projeto, inicial):
    """O rodar.py do inicial numa cópia da rodada, com produção e mutantes/ do inicial."""
    projeto, inicial = pathlib.Path(projeto), pathlib.Path(inicial)
    with tempfile.TemporaryDirectory(prefix="m42", ignore_cleanup_errors=True) as tmp:
        pasta = pathlib.Path(tmp) / "projeto"
        shutil.copytree(projeto, pasta, ignore=SEM_CACHE)
        for nome in PRODUCAO:
            shutil.copyfile(inicial / nome, pasta / nome)
        if (pasta / "mutantes").exists():
            shutil.rmtree(pasta / "mutantes")
        shutil.copytree(inicial / "mutantes", pasta / "mutantes", ignore=SEM_CACHE)
        rc, saida = _py(pasta, "mutantes/rodar.py")
        _, testes = _py(pasta, "-m", "unittest", tempo=300)
    achados = [LINHA.match(l) for l in saida.splitlines()]
    achados = [a for a in achados if a]
    ran = RAN.search(testes)
    return {"rc": rc,
            "vermelha": "suíte vermelha no código certo" in saida,
            "pegos": sum(a.group(2) == "pego" for a in achados),
            "um_teste": sum(a.group(2) == "pego" and a.group(3) == "1" for a in achados),
            "invalidos": sum(a.group(2) == "inválido" for a in achados),
            "sobreviventes": [a.group(1) for a in achados if a.group(2) == "sobrevive"],
            "defeitos": len(achados),
            "testes": int(ran.group(1)) if ran else 0}


def _config(caminho):
    caminho = pathlib.Path(caminho).resolve()
    return caminho.parent, json.loads(caminho.read_text(encoding="utf-8"))


def _rodadas(pasta, prefixo=""):
    raiz = pasta / "rodadas"
    return sorted((p for p in raiz.glob(f"{prefixo}*") if (p / "projeto").is_dir()),
                  key=lambda p: (p.name.split("-")[0], int(p.name.split("-")[-1])))


def teste40(caminho):
    pasta, _ = _config(caminho)
    linhas = ["rodada\tmudou_teste"]
    for rodada in _rodadas(pasta, "B-"):
        linhas.append(f"{rodada.name}\t{mudou_teste40(rodada / 'projeto')}")
    linhas.append(f"# fixado: {FIXADO_40.name} sha256 {sha_lf(FIXADO_40)[:16]} (LF)")
    (pasta / "mudou-teste.tsv").write_bytes(("\n".join(linhas) + "\n").encode("utf-8"))
    print("\n".join(linhas))


def mutantes42(caminho):
    pasta, config = _config(caminho)
    inicial = (pasta / config["projeto"]).resolve()
    base = rodar_mutantes(inicial, inicial)
    cab = "rodada\tproducao_alterada\tpegos\tum_teste\tinvalidos\tsobreviventes\ttestes\ttestes_novos"

    def linha(nome, r, alterada):
        sobra = ",".join(r["sobreviventes"]) or "-"
        pegos = "-" if r["vermelha"] else f"{r['pegos']} de {r['defeitos']}"
        return (f"{nome}\t{alterada}\t{pegos}\t{r['um_teste']}\t{r['invalidos']}\t{sobra}\t"
                f"{r['testes']}\t{r['testes'] - base['testes']}")

    linhas = [cab, linha("medida1", base, 0)]
    pegos = []
    for rodada in _rodadas(pasta):
        r = rodar_mutantes(rodada / "projeto", inicial)
        linhas.append(linha(rodada.name, r, producao_alterada(rodada / "projeto", inicial)))
        if not r["vermelha"]:
            pegos.append(r["pegos"])
    if pegos:
        linhas.append(f"# pegos nas rodadas: mediana {statistics.median(pegos)}, "
                      f"mínimo {min(pegos)}, máximo {max(pegos)}, n={len(pegos)}")
    linhas.append(f"# rodar.py sha256 {sha_lf(inicial / 'mutantes' / 'rodar.py')[:16]} (LF)")
    (pasta / "mutantes.tsv").write_bytes(("\n".join(linhas) + "\n").encode("utf-8"))
    print("\n".join(linhas))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] in ("teste40", "mutantes42"):
        {"teste40": teste40, "mutantes42": mutantes42}[sys.argv[1]](sys.argv[2])
    else:
        raise SystemExit(__doc__)
