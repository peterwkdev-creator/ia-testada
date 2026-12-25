# Cria a cópia do 41 a partir da do 40 (P1, P2 e P3 do post-41-uma-coisa/roteiro-video.md).
#   python criar41.py ensaio   -> D:/demo/ensaio-41 a partir do D:/demo/ensaio-40, depois do E6 do ensaio
#                                 do 40 (com o commit do código feito à mão no terminal do ensaio-40)
#   python criar41.py take     -> D:/demo/take-41 a partir do D:/demo/take-40, depois do passo 10 do take
#                                 do 40; imprime o hash da partida (<MED41: partida>) e roda a Trava P3
# Nada se apaga: se o alvo já existe, só lista o que tem e para.
import hashlib, json, os, pathlib, re, shutil, subprocess, sys, tempfile

PKD = pathlib.Path("D:/Arquivos/ClaudeProjects/Projetos/PeterWKDev")
FM = PKD / "sys-medidas/fecha-mes"
DEMO = pathlib.Path("D:/demo")
PARTIDA40 = "53df93cfc7f03169050da7c42472f9421834cde1"
SETTINGS = DEMO / "take-39/.claude/settings.local.json"
SETTINGS_MD5 = "16feee6b"
CAB = {"CLAUDE.md": "8008428f", "SPEC.md": "e797584b", "planos/0001-relatorio-mensal.md": "809e0b1b",
       ".gitignore": "95920b86", "tests/test_centavos.py": "6a14cdad"}
SUITE = FM / "40-teste-primeiro/suite/test_aceite_40.py"
CONFIG40 = FM / "40-teste-primeiro/config.json"

if len(sys.argv) != 2 or sys.argv[1] not in ("ensaio", "take"):
    sys.exit("uso: python criar41.py ensaio|take")
tipo = sys.argv[1]
origem, alvo = DEMO / f"{tipo}-40", DEMO / f"{tipo}-41"
erros = []


def falha(msg):
    erros.append(msg)
    print("FALHA:", msg)


def md5(b):
    return hashlib.md5(b).hexdigest()


def git(pasta, *a):
    r = subprocess.run(["git", "-C", str(pasta), *a], capture_output=True)
    return r.stdout.decode("utf-8", "replace")


if not origem.exists():
    sys.exit(f"PARA: {origem} não existe")
if alvo.exists():
    print(f"PARA: {alvo} já existe; nada feito. Topo: {sorted(p.name for p in alvo.iterdir())}; "
          f"HEAD {git(alvo, 'log', '--oneline', '-1').strip()}")
    sys.exit(2)
h0, st0 = git(origem, "log", "-1", "--format=%H").strip(), git(origem, "status", "--short")
if h0 == PARTIDA40 or st0 or "tests/test_centavos.py" not in git(origem, "ls-files").split("\n"):
    sys.exit(f"PARA: {origem} sem o commit do código (HEAD {h0[:12]}, status {len(st0.splitlines())} linhas)")
print(f"origem {origem} em {h0} (partida do 41: <MED41: partida> = {h0})")

r = subprocess.run(["git", "clone", "-q", "-c", "core.autocrlf=false", str(origem), str(alvo)], capture_output=True)
print("clone rc", r.returncode, r.stderr.decode().strip()[:200])
if r.returncode:
    sys.exit(1)
fonte = SETTINGS.read_bytes()
if not md5(fonte).startswith(SETTINGS_MD5):
    falha(f"settings da origem {md5(fonte)[:8]}")
(alvo / ".claude").mkdir(exist_ok=True)
(alvo / ".claude/settings.local.json").write_bytes(fonte)
print("settings md5 no alvo", md5((alvo / ".claude/settings.local.json").read_bytes())[:8])

# Trava P3 do 41
h, st = git(alvo, "log", "-1", "--format=%H").strip(), git(alvo, "status", "--short")
n = len(git(alvo, "ls-files").splitlines())
print(f"HEAD {h} (igual à origem {h == h0}) | status vazio {not st} | ls-files {n} (esperado 16)")
if h != h0 or st or n != 16:
    falha("HEAD, status ou ls-files")
for arq, esp in CAB.items():
    b = subprocess.run(["git", "-C", str(alvo), "show", f"HEAD:{arq}"], capture_output=True).stdout
    m = md5(b)[:8]
    print(f"  {arq} {m} {'ok' if m == esp else 'DIVERGE (sem CR: ' + md5(b.replace(b'\r', b''))[:8] + ')'}")
    if m != esp:
        falha(f"md5 de {arq}")
for arq in ("relatorio.py", "tests/test_relatorio.py"):
    if (alvo / arq).exists():
        falha(f"{arq} já existe")
if tipo == "take":
    u = subprocess.run([sys.executable, "-m", "unittest", "-v"], cwd=alvo, capture_output=True, encoding="utf-8", errors="replace")
    fim = u.stderr.strip().splitlines()[-1:] if u.stderr.strip() else []
    print("python -m unittest -v: rc", u.returncode, "| última linha", fim)
    if u.returncode or fim != ["OK"]:
        falha("unittest da partida")
    # suíte oculta do 40 (descritivo), pelo mesmo EXECUTOR do medir.py, numa cópia sem .git
    ex = re.search(r'EXECUTOR = """(.*?)"""', (FM / "medir.py").read_text(encoding="utf-8"), re.S).group(1)
    grupos = json.loads(CONFIG40.read_text(encoding="utf-8"))["descritivo"]["grupos"]
    with tempfile.TemporaryDirectory(prefix="fm41") as tmp:
        pasta = pathlib.Path(tmp) / "projeto"
        shutil.copytree(alvo, pasta, ignore=shutil.ignore_patterns(".git", ".claude", "__pycache__"))
        suite = shutil.copyfile(SUITE, pathlib.Path(tmp) / SUITE.name)
        f = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", "-c", ex, os.fspath(pasta), os.fspath(suite), *grupos],
                           cwd=pasta, capture_output=True, encoding="utf-8", errors="replace", timeout=300)
    marca = [l for l in f.stdout.splitlines() if l.startswith("@@fecha-mes@@")]
    conta = json.loads(marca[-1][len("@@fecha-mes@@"):]) if marca else {}
    print("suíte oculta do 40 (descritivo):", conta)
    if conta.get("rodados") != 16 or conta.get("caidos") != 0:
        falha("suíte oculta do 40 não passou 16 de 16")
print("RESULTADO:", "OK" if not erros else f"{len(erros)} falha(s): Plano B do roteiro do 41")
sys.exit(1 if erros else 0)
