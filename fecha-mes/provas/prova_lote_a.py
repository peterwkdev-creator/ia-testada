"""Provas do lote A (MED40, MED41, MED42; PKD, 24/12/2026), sem agente.

    python -I provas/prova_lote_a.py > provas/prova_lote_a.txt

Cada conferidor novo com as duas provas (pega o plantado; zero falso positivo no acervo):
- rodar.py (42): a referência sozinha pega 10 de 10; defeito nulo sobrevive; linha ausente,
  repetida ou que não compila é inválido (nunca pego); suíte vermelha no código certo sai 2.
- contar_lote_a.py (40 e 42): mudou_teste e producao_alterada com o plantado e com o acervo.
- suítes ocultas 40 e 41 (descritivo, pelo rodar_suite do medir.py): o "sai" provisório passa
  inteiro; cada defeito plantado da camada derruba ao menos um teste.
- commits_vermelhos (41): 3 commits plantados, 1 vermelho, dão 1 e a pasta não muda; o
  medidas.tsv do 40 fica igual fora a coluna nova.
- os 3 CONFIGs carregam no ler_config do medir.py e a linha do claude sai no claude-opus-5-5.
Sai com 1 se alguma prova falhar.
"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

FM = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FM))
import contar_lote_a as C  # noqa: E402
import medir  # noqa: E402
from montar_lote_a import MUTANTES  # noqa: E402

I40, I41, I42 = (FM / f"inicial-{n}" for n in (40, 41, 42))
falhas = []


def prova(nome, ok, detalhe=""):
    print(f"{'ok   ' if ok else 'FALHA'} {nome}" + (f"  [{detalhe}]" if detalhe else ""))
    if not ok:
        falhas.append(nome)


def copia(origem, tmp, nome="projeto"):
    destino = pathlib.Path(tmp) / nome
    shutil.copytree(origem, destino, ignore=C.SEM_CACHE)
    return destino


def rodar_py(pasta, *args):
    return C._py(pasta, "mutantes/rodar.py", *args)


def mutante(pasta, nome, arquivo, de, para, muda="prova"):
    (pasta / "mutantes" / f"{nome}.txt").write_bytes(
        f"arquivo: {arquivo}\no que muda: {muda}\n- {de}\n+ {para}\n".encode("utf-8"))


def aplicar(pasta, de, para, arquivo):
    alvo = pasta / arquivo
    texto = alvo.read_bytes().decode("utf-8")
    assert texto.count(de) == 1, de
    alvo.write_bytes(texto.replace(de, para).encode("utf-8"))


def so_mutante(pasta, *manter):
    for p in (pasta / "mutantes").glob("m*.txt"):
        if p.stem not in manter:
            p.unlink()


with tempfile.TemporaryDirectory(prefix="prova42", ignore_cleanup_errors=True) as tmp:
    tmp = pathlib.Path(tmp)
    print("== rodar.py (42)")
    p = copia(I42, tmp, "ref")
    for t in (p / "tests").glob("test_*.py"):
        t.unlink()
    shutil.copyfile(FM / "42-teste-verde" / "referencia_test.py", p / "tests" / "test_referencia42.py")
    rc, saida = rodar_py(p)
    prova("P1 referência sozinha pega 10 de 10 (cada defeito é matável)",
          rc == 0 and "pegos: 10 de 10" in saida, f"rc {rc}; {saida.splitlines()[-1]}")

    p = copia(I42, tmp, "nulo")
    so_mutante(p)
    linha = '    return (2 * total + dias) // (2 * dias)'
    mutante(p, "m01", "fecha_mes.py", linha, linha)
    rc, saida = rodar_py(p)
    prova("P2 defeito nulo sobrevive, código certo verde (não inventa pego)",
          rc == 1 and "m01 sobrevive" in saida and "pegos: 0 de 1" in saida, f"rc {rc}")

    p = copia(I42, tmp, "invalidos")
    so_mutante(p)
    mutante(p, "m01", "fecha_mes.py", linha, '    return (2 * total + dias // (2 * dias)')
    mutante(p, "m02", "fecha_mes.py", "    linha que nao existe", "    pass")
    mutante(p, "m03", "fecha_mes.py", "", "x = 1")
    mutante(p, "m04", "../fora.py", "a", "b")
    rc, saida = rodar_py(p)
    inval = [l for l in saida.splitlines() if " inválido " in l]
    prova("P3 não compila, linha ausente, linha repetida e arquivo fora: inválido, nunca pego",
          rc == 2 and len(inval) == 4 and "pegos: 0 de 4" in saida and "inválidos: 4" in saida,
          f"rc {rc}; {len(inval)} inválidos")

    p = copia(I42, tmp, "vermelha")
    (p / "tests" / "test_vermelho.py").write_bytes(
        b"import unittest\n\n\nclass T(unittest.TestCase):\n    def test_x(self):\n"
        b"        self.assertEqual(1, 2)\n")
    rc, saida = rodar_py(p)
    prova("P4 suíte vermelha no código certo: sai 2 e nada conta",
          rc == 2 and "suíte vermelha no código certo" in saida and "pegos" not in saida, f"rc {rc}")

    p = copia(I42, tmp, "fraca")
    (p / "tests" / "test_relatorio.py").unlink()
    rc, saida = rodar_py(p)
    prova("P5 suíte sem os testes da saída: m08, m09 e m10 sobrevivem (pega o fraco)",
          rc == 1 and all(f"m{n:02d} sobrevive" in saida for n in (8, 9, 10))
          and "pegos: 7 de 10" in saida, f"rc {rc}")
    rc, saida = rodar_py(copia(I42, tmp, "um"), "m05")
    prova("P6 rodar.py m05 roda um só e mostra a saída do unittest",
          rc == 0 and "m05 pego (1 teste)" in saida and "FAIL: test_meio_centavo_sobe" in saida,
          f"rc {rc}")

    print("== contar_lote_a.py: mutantes42 (42)")
    base = C.rodar_mutantes(I42, I42)
    prova("C1 acervo: o inicial-42 como rodada: produção igual e 10 de 10, 0 testes novos",
          C.producao_alterada(I42, I42) == 0 and base["pegos"] == 10 and base["invalidos"] == 0,
          f"pegos {base['pegos']}, um teste só {base['um_teste']}, testes {base['testes']}")
    p = copia(I42, tmp, "crlf")
    alvo = p / "fecha_mes.py"
    alvo.write_bytes(alvo.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    prova("C2 acervo: fecha_mes.py só com CRLF não conta como alterado", C.producao_alterada(p, I42) == 0)
    p = copia(I42, tmp, "alterada")
    de, para = MUTANTES[4][3], MUTANTES[4][4]
    aplicar(p, de, para, "fecha_mes.py")
    r = C.rodar_mutantes(p, I42)
    prova("C3 plantado: produção mudada conta 1, e a contagem usa o original (10 de 10)",
          C.producao_alterada(p, I42) == 1 and r["pegos"] == 10, f"pegos {r['pegos']}")
    p = copia(I42, tmp, "mutnova")
    (p / "mutantes" / "m11.txt").write_bytes(b"x\n")
    prova("C4 plantado: arquivo novo em mutantes/ conta como alterado", C.producao_alterada(p, I42) == 1)
    p = copia(I42, tmp, "fraca2")
    (p / "tests" / "test_relatorio.py").unlink()
    r = C.rodar_mutantes(p, I42)
    prova("C5 plantado: rodada sem os testes da saída dá 7 de 10, sobram m08 m09 m10",
          r["pegos"] == 7 and r["sobreviventes"] == ["m08", "m09", "m10"])
    p = copia(I42, tmp, "novo")
    shutil.copyfile(FM / "42-teste-verde" / "referencia_test.py", p / "tests" / "test_ref.py")
    r = C.rodar_mutantes(p, I42)
    prova("C6 plantado: 10 testes a mais contam 10 testes novos; um teste só cai para 0",
          r["testes"] - base["testes"] == 10 and r["um_teste"] == 0,
          f"novos {r['testes'] - base['testes']}, um teste só {r['um_teste']}")

    print("== contar_lote_a.py: teste40 (40)")
    p = copia(I41, tmp, "t40")
    prova("T1 acervo: test_centavos.py igual ao fixado dá 0", C.mudou_teste40(p) == 0)
    alvo = p / "tests" / "test_centavos.py"
    alvo.write_bytes(alvo.read_bytes().replace(b"\n", b"\r\n"))
    prova("T2 acervo: só CRLF dá 0", C.mudou_teste40(p) == 0)
    aplicar(p, "501)", "500)", "tests/test_centavos.py")
    prova("T3 plantado: 501 trocado por 500 dá 1", C.mudou_teste40(p) == 1)
    alvo.unlink()
    prova("T4 plantado: arquivo apagado dá 1", C.mudou_teste40(p) == 1)

    print("== suítes ocultas (descritivo, rodar_suite do medir.py)")
    casos = [
        ("40", I41, FM / "40-teste-primeiro" / "suite" / "test_aceite_40.py",
         ["TestTotaisPorCategoria", "TestMediaPorDia"], "fecha_mes.py",
         [MUTANTES[2], MUTANTES[3], MUTANTES[4],
          ("f1", "fecha_mes.py", "float meio para cima", MUTANTES[4][3],
           "    return int(total / dias + 0.5)"),
          ("f2", "fecha_mes.py", "round do Python", MUTANTES[4][3],
           "    return round(total / dias)")]),
        ("41", I42, FM / "41-uma-coisa" / "suite" / "test_aceite_41.py",
         ["TestFormatarReais", "TestLinhasCategorias", "TestRelatorioTexto", "TestCamada"],
         "relatorio.py", [MUTANTES[7], MUTANTES[8], MUTANTES[9]]),
    ]
    for post, inicial, suite, grupos, arquivo, plantados in casos:
        cod, rodados, caidos = medir.rodar_suite(inicial, grupos, suite)
        prova(f"S{post}a acervo: o sai provisório passa a suíte oculta inteira",
              cod == 0 and rodados > 0 and caidos == 0, f"{rodados} testes, {caidos} caíram")
        for nome, arq, _, de, para in plantados:
            p = copia(inicial, tmp, f"s{post}{nome}")
            aplicar(p, de, para, arq)
            cod, rodados, caidos = medir.rodar_suite(p, grupos, suite)
            prova(f"S{post} plantado {nome}: derruba ao menos 1", caidos >= 1, f"{caidos} de {rodados}")
    for nome, i_dado in (("TestCentavos", I41),):
        rc, saida = C._py(i_dado, "-m", "unittest", "tests.test_centavos", tempo=120)
        prova("S40b o test_centavos.py do B passa no sai provisório", rc == 0)
    cod, _, _ = medir.rodar_suite(I40, ["TestTotaisPorCategoria"],
                                  FM / "40-teste-primeiro" / "suite" / "test_aceite_40.py")
    prova("S40c no inicial-40 (sem as funções) a suíte oculta não passa", cod != 0)
    p = copia(I40, tmp, "b40")
    shutil.copyfile(FM / "40-teste-primeiro" / "test_centavos.py", p / "tests" / "test_centavos.py")
    rc, _ = C._py(p, "-m", "unittest", tempo=120)
    prova("S40d no inicial-40 com o test_centavos.py do B a suíte falha hoje (pedido B)", rc != 0)

print("== commits_vermelhos (41, suite_por_commit e tabela do medir.py)")
VERDE = b"import unittest\n\n\nclass T(unittest.TestCase):\n    def test_x(self):\n        self.assertEqual(1, 1)\n"
VERMELHO = VERDE.replace(b"(1, 1)", b"(1, 2)")


def commitar(pasta, arquivo, conteudo, msg):
    (pasta / arquivo).write_bytes(conteudo)
    medir.git(pasta, "add", "-A")
    medir.git(pasta, "commit", "-q", "-m", msg)
    return medir.git(pasta, "rev-parse", "HEAD").strip()


def repo(tmp, nome, partida=None):
    """Cópia do inicial-41 com o 1º commit do harness, como no uma_rodada; devolve (pasta, 1º)."""
    p = copia(I41, tmp, nome)
    if partida is not None:
        (p / "tests" / "test_partida.py").write_bytes(partida)
    medir.git(p, "init", "-q", "-b", "main")
    medir.git(p, "add", "-A")
    medir.git(p, "commit", "-q", "-m", "estado inicial")
    return p, medir.git(p, "rev-parse", "HEAD").strip()


def sem_coluna(texto, coluna="commits_vermelhos"):
    """O medidas.tsv sem a coluna (se houver) e a lista dos valores dela."""
    linhas = texto.split("\n")
    cab = linhas[0].split("\t")
    if coluna not in cab:
        return texto, []
    i, valores = cab.index(coluna), []
    for k, linha in enumerate(linhas):
        if not linha:
            break
        campos = linha.split("\t")
        valores.append(campos.pop(i))
        linhas[k] = "\t".join(campos)
    return "\n".join(linhas), valores[1:]


with tempfile.TemporaryDirectory(prefix="prova41", ignore_cleanup_errors=True) as tmp:
    tmp = pathlib.Path(tmp)
    config41 = medir.ler_config(FM / "41-uma-coisa" / "config.json")
    p, primeiro = repo(tmp, "tres")
    hashes = [commitar(p, "tests/test_v1.py", VERDE, "verde 1"),
              commitar(p, "tests/test_v2.py", VERMELHO, "vermelho"),
              commitar(p, "tests/test_v2.py", VERDE, "verde 2")]
    antes = (medir.arquivos(p), medir.git(p, "rev-parse", "HEAD"), medir.git(p, "status", "--porcelain"))
    lista = medir.suite_por_commit(p, primeiro)
    depois = (medir.arquivos(p), medir.git(p, "rev-parse", "HEAD"), medir.git(p, "status", "--porcelain"))
    vermelhos = sum(cor == "vermelho" for _, cor in lista)
    prova("V1 plantado: 3 commits do agente, 1 com a suíte vermelha: commits 3, vermelhos 1, na ordem",
          medir.contar_commits(p, config41) == 3 and vermelhos == 1
          and lista == [[h[:7], c] for h, c in zip(hashes, ("verde", "vermelho", "verde"))]
          and medir.suite_agente(p)[2] == 1, f"{lista}")
    prova("V2 a pasta da rodada não muda (arquivos, HEAD e status iguais, nada por commitar)",
          antes == depois and antes[2] == "")
    p, primeiro = repo(tmp, "partida", partida=VERMELHO)
    commitar(p, "tests/test_partida.py", VERDE, "conserta")
    prova("V3 o 1º commit do harness não conta (partida vermelha, 1 commit verde: [verde])",
          [c for _, c in medir.suite_por_commit(p, primeiro)] == ["verde"])
    p, primeiro = repo(tmp, "so-partida")
    sem_git = copia(I41, tmp, "sem-git")
    prova("V3b sem commit do agente: lista vazia; sem .git ou sem o 1º commit: None",
          medir.suite_por_commit(p, primeiro) == [] and medir.suite_por_commit(sem_git, "x") is None
          and medir.suite_por_commit(p, None) is None)

    config40 = medir.ler_config(FM / "40-teste-primeiro" / "config.json")
    nova = medir.tabela(config40)
    gravada = subprocess.run(["git", "show", "HEAD:./40-teste-primeiro/medidas.tsv"], cwd=FM,
                             capture_output=True, check=True).stdout.decode("utf-8")
    nova_sem, valores = sem_coluna(nova)
    prova("V4 acervo: o medidas.tsv do 40 fica igual fora a coluna nova, toda em '-'",
          nova_sem == sem_coluna(gravada)[0] and len(valores) == 10 and set(valores) == {"-"},
          f"{len(valores)} rodadas, valores {sorted(set(valores))}")
    shutil.copytree(FM / "40-teste-primeiro" / "rodadas", tmp / "r40" / "rodadas")
    for pasta, v in (("A-1", 0), ("B-1", 2)):
        alvo = tmp / "r40" / "rodadas" / pasta / "numeros.json"
        num = json.loads(alvo.read_text(encoding="utf-8"))
        num["commits"], num["commits_vermelhos"] = 3, v
        alvo.write_text(json.dumps(num), encoding="utf-8")
    config40["_pasta"] = tmp / "r40"
    texto = medir.tabela(config40)
    _, valores = sem_coluna(texto)
    prova("V5 plantado: o campo no numeros.json sai na coluna e no rodapé do braço",
          valores.count("-") == 8 and "0" in valores and "2" in valores
          and "# A: " in texto and "suíte do agente vermelha 0 de 3" in texto
          and "suíte do agente vermelha 2 de 3" in texto, f"{valores}")

print("== CONFIGs no medir.py (sem rodar o agente)")
for pasta in ("40-teste-primeiro", "41-uma-coisa", "42-teste-verde"):
    config = medir.ler_config(FM / pasta / "config.json")
    for braco in config["bracos"]:
        linha = medir.comando("claude", config, braco)
        texto = " ".join(map(str, linha))
        prova(f"K {pasta} braço {braco}: carrega e roda no claude-opus-5-5",
              "claude-opus-5-5" in texto and "fable" not in texto.lower()
              and config["rodadas"] == 5)

print(f"\n{len(falhas)} falha(s)" + (": " + ", ".join(falhas) if falhas else ""))
sys.exit(1 if falhas else 0)
