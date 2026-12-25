# Preparo fora da câmera dos takes 40 e 41 (P1, P2, P3 e P7 do post-40-teste-primeiro/roteiro-video.md
# e P7 do post-41-uma-coisa/roteiro-video.md). Cria D:/demo/ensaio-40 e D:/demo/take-40 a partir do
# D:/demo/take-39 (partida 53df93c), copia o settings byte a byte, roda a Trava da Entrada e grava
# pedido-40.txt e pedido-41.txt. Nada se apaga em D:/demo: pasta que já existe só é conferida.
# O ensaio-41 e o take-41 saem do criar41.py, depois do E6 do ensaio do 40 e do take do 40.
import hashlib, json, pathlib, re, subprocess, sys

PKD = pathlib.Path("D:/Arquivos/ClaudeProjects/Projetos/PeterWKDev")
FM = PKD / "sys-medidas/fecha-mes"
SCR = pathlib.Path(__file__).resolve().parent
DEMO = pathlib.Path("D:/demo")
ORIGEM = DEMO / "take-39"
PARTIDA = "53df93cfc7f03169050da7c42472f9421834cde1"
SETTINGS_MD5 = "16feee6b"
CAB = {"CLAUDE.md": "8008428f", "SPEC.md": "e797584b", "fecha_mes.py": "03a213b9",
       "planos/0001-relatorio-mensal.md": "809e0b1b", ".gitignore": "95920b86"}
TESTE = FM / "40-teste-primeiro/test_centavos.py"
TESTE_MD5 = "6a14cdad"
PEDIDOS = [(40, PKD / "post-40-teste-primeiro/roteiro-video.md", FM / "40-teste-primeiro/config.json", 6),
           (41, PKD / "post-41-uma-coisa/roteiro-video.md", FM / "41-uma-coisa/config.json", 14)]

erros = []


def falha(msg):
    erros.append(msg)
    print("FALHA:", msg)


def md5(b):
    return hashlib.md5(b).hexdigest()


def git(alvo, *a):
    r = subprocess.run(["git", "-C", str(alvo), *a], capture_output=True)
    return r.returncode, r.stdout, r.stderr


def head(alvo):
    return git(alvo, "log", "-1", "--format=%H")[1].decode().strip()


def status(alvo):
    return git(alvo, "status", "--short")[1].decode()


# P1: clones (autocrlf=false: o clone CRLF mudou os md5 no 38)
for nome in ("ensaio-40", "take-40"):
    alvo = DEMO / nome
    if alvo.exists():
        h, st = head(alvo), status(alvo)
        topo = sorted(p.name for p in alvo.iterdir())
        if h == PARTIDA and not st:
            print(nome, "JA EXISTE na partida e limpo: só conferido")
        else:
            falha(f"{nome} já existe com outro estado (HEAD {h[:12]}, status {len(st.splitlines())} linhas, topo {topo}); nada feito")
        continue
    rc, _, err = git(DEMO, "clone", "-q", "-c", "core.autocrlf=false", str(ORIGEM), str(alvo))
    print(nome, "clone rc", rc, err.decode().strip()[:200])
    if rc:
        falha(f"clone de {nome}")

# P2: settings byte a byte do take-39
fonte = (ORIGEM / ".claude/settings.local.json").read_bytes()
if not md5(fonte).startswith(SETTINGS_MD5):
    falha(f"settings da origem com md5 {md5(fonte)[:8]}, esperado {SETTINGS_MD5}")
json.loads(fonte)
for nome in ("ensaio-40", "take-40"):
    p = DEMO / nome / ".claude/settings.local.json"
    if p.exists() and p.read_bytes() != fonte:
        falha(f"{p} já existe com outro conteúdo (md5 {md5(p.read_bytes())[:8]}); não sobrescrito")
        continue
    p.parent.mkdir(exist_ok=True)
    if not p.exists():
        p.write_bytes(fonte)
    alvo_md5 = md5(p.read_bytes())
    print(nome, "settings md5 no alvo", alvo_md5[:8], "| status --short:", repr(status(DEMO / nome)))
    if not alvo_md5.startswith(SETTINGS_MD5):
        falha(f"{nome}: settings no alvo {alvo_md5[:8]}")

# P3: Trava da Entrada nas duas cópias
teste_md5 = md5(TESTE.read_bytes())
print("arquivo do braço B", TESTE.name, teste_md5[:8])
if not teste_md5.startswith(TESTE_MD5):
    falha(f"test_centavos.py da medida com md5 {teste_md5[:8]}")
for nome in ("ensaio-40", "take-40"):
    alvo = DEMO / nome
    h, st = head(alvo), status(alvo)
    n = len(git(alvo, "ls-files")[1].decode().splitlines())
    ok = h == PARTIDA and not st and n == 15 and not (alvo / "tests/test_centavos.py").exists()
    md5s = {}
    for arq, esp in CAB.items():
        b = git(alvo, "show", f"HEAD:{arq}")[1]
        m = md5(b)[:8]
        if m != esp and md5(b.replace(b"\r", b""))[:8] == esp:
            m += "(igual sem CR)"
        md5s[arq] = m
        ok = ok and m == esp
    print(f"{nome} trava P3: HEAD {h[:12]} | status vazio {not st} | ls-files {n} | md5 {md5s} | "
          f"tests/test_centavos.py existe {(alvo / 'tests/test_centavos.py').exists()} -> {'PASSA' if ok else 'DIVERGE'}")
    if not ok:
        falha(f"trava P3 de {nome}")

# P7: pedidos byte a byte do bracos.B (o mesmo regex do "Pronto quando" 1)
for post, rot, cfg, linhas in PEDIDOS:
    t = rot.read_text(encoding="utf-8")
    b = re.findall(r"\x60\x60\x60text\n(.*?)\n\x60\x60\x60", t, re.S)[0]
    c = json.loads(cfg.read_text(encoding="utf-8"))["bracos"]["B"]
    if b != c:
        falha(f"pedido {post}: bloco do roteiro diferente do bracos.B")
        continue
    dado = c.encode("utf-8")
    p = SCR / f"pedido-{post}.txt"
    if p.exists() and p.read_bytes() != dado:
        falha(f"{p.name} já existe com outro conteúdo; não sobrescrito")
        continue
    if not p.exists():
        p.write_bytes(dado)
    lido = p.read_bytes()
    print(f"{p.name} md5 {md5(lido)} | igual ao bracos.B {lido == dado} | linhas {lido.count(b'\n') + 1} "
          f"(esperado {linhas}) | bytes {len(lido)} | BOM {lido.startswith(b'\xef\xbb\xbf')} | CR {lido.count(b'\r')} "
          f"| LF final {lido.endswith(b'\n')}")
    if lido.count(b"\n") + 1 != linhas or lido.count(b"\r") or lido.endswith(b"\n"):
        falha(f"{p.name} fora do formato")

print("RESULTADO:", "OK" if not erros else f"{len(erros)} falha(s)")
sys.exit(1 if erros else 0)
