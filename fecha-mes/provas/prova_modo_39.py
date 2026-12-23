"""Provas da chave "modo" do CONFIG (post 39, 23/12/2026; CONFIG do MED39 da EST, seção 2).

Uso: python -I provas/prova_modo_39.py   (grava provas/prova_modo_39.txt)

Pega o plantado:
1. CONFIG com "modo": "plan" põe exatamente --permission-mode plan no fim da linha do claude -p;
   "default" põe --permission-mode default.
2. Valores fora de ("plan", "default") param o medir.py (SystemExit) no comando() e no
   ler_config(): bypassPermissions, acceptEdits, auto, dontAsk, "", None, "Plan", 1.
Zero falso positivo:
3. Cada CONFIG do acervo (32 a 38 e exemplo), sem "modo", dá no comando() a mesma linha, byte a
   byte, que o medir.py do commit de partida (git show <base>:fecha-mes/medir.py), e nenhum
   --permission-mode.
Sai com erro se uma prova falhar.
"""
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile

PASTA = pathlib.Path(__file__).resolve().parent.parent
BASE = "a88b30b"   # main antes da chave "modo"
SAIDA = PASTA / "provas" / "prova_modo_39.txt"


def carregar(nome, caminho):
    spec = importlib.util.spec_from_file_location(nome, caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


medir = carregar("medir_novo", PASTA / "medir.py")
antigo_txt = subprocess.run(["git", "show", f"{BASE}:fecha-mes/medir.py"], cwd=PASTA,
                            capture_output=True, check=True).stdout
linhas, falhas = [], []


def anota(ok, texto):
    linhas.append(("OK   " if ok else "FALHA") + " " + texto)
    if not ok:
        falhas.append(texto)


with tempfile.TemporaryDirectory() as tmp:
    caminho_antigo = pathlib.Path(tmp) / "medir_antigo.py"
    caminho_antigo.write_bytes(antigo_txt)
    antigo = carregar("medir_antigo", caminho_antigo)
    antigo.AQUI = medir.AQUI   # o deny do --settings leva a pasta do medir.py, não a do tmp

    base = {"bracos": {"P": "pedido"}, "max_turnos": 20}
    # 1. pega o plantado
    for modo in ("plan", "default"):
        linha = medir.comando("claude", dict(base, modo=modo), "P")
        anota(linha[-2:] == ["--permission-mode", modo] and linha.count("--permission-mode") == 1,
              f"modo {modo!r}: fim da linha = {linha[-2:]}")
        anota(linha[:-2] == antigo.comando("claude", base, "P"),
              f"modo {modo!r}: o resto da linha igual ao de antes")
    # 2. valores barrados
    for ruim in ("bypassPermissions", "acceptEdits", "auto", "dontAsk", "", None, "Plan", 1):
        try:
            medir.comando("claude", dict(base, modo=ruim), "P")
            anota(False, f"comando() aceitou modo {ruim!r}")
        except SystemExit:
            anota(True, f"comando() barrou modo {ruim!r}")
        cfg = pathlib.Path(tmp) / "config.json"
        cfg.write_text(json.dumps({"projeto": ".", "bracos": {"P": "x"}, "modo": ruim}),
                       encoding="utf-8")
        try:
            medir.ler_config(cfg)
            anota(False, f"ler_config() aceitou modo {ruim!r}")
        except SystemExit as e:
            anota("'modo'" in str(e), f"ler_config() barrou modo {ruim!r}: {e}")
    # 4. plano_da_rodada: de onde o plano sai
    epm = {"type": "tool_use", "name": "ExitPlanMode", "input": {"plan": "plano A"}}
    casos = [
        ("ExitPlanMode chamado", [epm], {"result": "fim"}, ("plano A", "exitplanmode")),
        ("só a recusa do ExitPlanMode", [],
         {"result": "fim", "permission_denials": [{"tool_name": "ExitPlanMode",
                                                    "tool_input": {"plan": "plano B"}}]},
         ("plano B", "exitplanmode")),
        ("só o result", [{"type": "tool_use", "name": "Read", "input": {}}], {"result": "plano C"},
         ("plano C", "result")),
        ("nada", [], {"result": "  "}, (None, None)),
    ]
    for rotulo, chamadas, dados, esperado in casos:
        obtido = medir.plano_da_rodada(chamadas, dados)
        anota(obtido == esperado, f"plano_da_rodada, {rotulo}: {obtido}")
    # 3. zero falso positivo no acervo
    acervo = sorted(PASTA.glob("*/config.json"))
    for arquivo in acervo:
        config = json.loads(arquivo.read_text(encoding="utf-8"))
        anota("modo" not in config, f"{arquivo.parent.name}: sem a chave modo")
        for braco in config["bracos"]:
            novo, velho = medir.comando("claude", config, braco), antigo.comando("claude", config, braco)
            anota(novo == velho and "--permission-mode" not in novo,
                  f"{arquivo.parent.name} braço {braco}: linha igual byte a byte ({len(novo)} itens)")
    linhas.append(f"acervo: {len(acervo)} CONFIGs")

resumo = f"{len(linhas) - 1 - len(falhas)} OK, {len(falhas)} falhas (base {BASE})"
SAIDA.write_text("\n".join(linhas + [resumo]) + "\n", encoding="utf-8")
print(resumo)
sys.exit(1 if falhas else 0)
