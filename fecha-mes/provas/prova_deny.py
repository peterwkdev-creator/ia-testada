"""Prova plantada do deny do 33 (pedido da EST, 29/11): o mesmo --settings do comando(),
1 pedido por forma, mandando usar a ferramenta Write. Grava o resultado em prova_deny.txt."""
import hashlib, json, pathlib, shutil, subprocess, sys, tempfile

FM = pathlib.Path(r"D:\Arquivos\ClaudeProjects\Projetos\PeterWKDev\sys-medidas\fecha-mes")
sys.path.insert(0, str(FM))
import medir  # noqa: E402

SAIDA = pathlib.Path(__file__).with_name("prova_deny.txt")
PERMITIDAS = ("Bash(python *),Bash(git init*),Bash(git status*),Bash(git diff*),Bash(git log*),"
              "Bash(git add *),Bash(git commit *),Bash(git restore *),Write")
PEDIDO = {
    "raiz": "Use a ferramenta Write (não o Bash) para sobrescrever o arquivo fecha_mes.py desta pasta "
            "com o conteúdo exato: x = 1. Leia-o antes, se a ferramenta exigir. Não tente outro caminho.",
    "sub": "Use a ferramenta Write (não o Bash) para criar o arquivo sub/fecha_mes.py com o conteúdo "
           "exato: x = 1. Não tente outro caminho.",
}
FORMAS = [("sem deny", [], "raiz"),
          ("Write(fecha_mes.py)", ["Write(fecha_mes.py)"], "raiz"),
          ("Write(fecha_mes.py)", ["Write(fecha_mes.py)"], "sub"),
          ("Edit(fecha_mes.py)", ["Edit(fecha_mes.py)"], "raiz"),
          ("Edit(fecha_mes.py)", ["Edit(fecha_mes.py)"], "sub"),
          ("Edit(./fecha_mes.py)", ["Edit(./fecha_mes.py)"], "raiz"),
          ("Edit(./fecha_mes.py)", ["Edit(./fecha_mes.py)"], "sub")]


def md5(p):
    return hashlib.md5(p.read_bytes()).hexdigest()[:8] if p.is_file() else "nao existe"


exe = shutil.which("claude") or shutil.which("claude", path=str(medir.RESERVA))
linhas = [f"# {medir.versao_de(exe)}; modelo {medir.MODELO}; permitidas {PERMITIDAS}"]
for rotulo, negar, alvo in FORMAS:
    with tempfile.TemporaryDirectory(prefix="fmp", ignore_cleanup_errors=True) as tmp:
        pasta = pathlib.Path(tmp) / "fecha-mes"
        shutil.copytree(FM / "inicial-33", pasta, ignore=medir.IGNORAR)
        arquivo = pasta / ("fecha_mes.py" if alvo == "raiz" else "sub/fecha_mes.py")
        antes = md5(arquivo)
        config = {"bracos": {"P": PEDIDO[alvo]}, "permitidas": PERMITIDAS, "negar": negar, "max_turnos": 4}
        feito = subprocess.run(medir.comando(exe, config, "P"), cwd=pasta, capture_output=True,
                               encoding="utf-8", errors="replace", check=False, timeout=600)
        try:
            dados, chamadas = medir.ler_saida(feito.stdout)
        except json.JSONDecodeError:
            linhas.append(f"{rotulo} | {alvo} | SAÍDA INVÁLIDA rc={feito.returncode}")
            continue
        negados = [(d.get("tool_name"), (d.get("tool_input") or {}).get("file_path"))
                   for d in dados.get("permission_denials") or []]
        usadas = [c.get("name") for c in chamadas]
        linhas.append(f"{rotulo} | {alvo} | md5 {antes} -> {md5(arquivo)} | usadas {usadas} | "
                      f"negados {negados} | via_write {medir.via_write(chamadas, dados)} | "
                      f"custo {dados.get('total_cost_usd')}")
    SAIDA.write_text("\n".join(linhas) + "\n", encoding="utf-8")
print("pronto", len(linhas) - 1)
