"""Harness da série Fecha-mês: N rodadas por braço no Claude Code e a suíte de aceite oculta.

Uso:
    python -I medir.py provar
    python -I medir.py rodar CONFIG.json [rodadas] [BRAÇO]   (padrão: 5, todos os braços)
    python -I medir.py contar CONFIG.json

"provar" roda a suíte oculta (aceite/test_aceite.py) contra a referência
(referencia/fecha_mes.py), que tem de passar inteira, e contra cada defeito de
aceite/defeitos.json (a referência com um trecho trocado), que tem de
derrubar ao menos um teste. Sai com erro se uma das duas provas falhar.

O CONFIG.json de um post diz o estado inicial do projeto e a frase de cada
braço:

    {"projeto": "inicial", "git": true,
     "bracos": {"A": "frase sem a prática", "B": "frase com a prática"},
     "grupos": ["TestCentavos", "TestLerExtrato"]}

"projeto" é relativo ao CONFIG; "grupos" (opcional, padrão: a suíte toda) são
as classes da suíte que o pedido cobre; "max_turnos", "ferramentas" e
"permitidas" são opcionais. Cada rodada copia SÓ a pasta do projeto para uma
pasta temporária nova (a suíte e a referência nunca entram lá), faz o 1º
commit se "git" e roda uma vez, no modelo fixo (MODELO, ou "modelo" no
CONFIG; nunca o padrão do CLI, que muda sem aviso),

    claude -p "<frase do braço>" --model claude-opus-5-5

sem guardar a sessão, sem os ganchos do usuário e sem o CLAUDE.md global
(claudeMdExcludes). Os braços se alternam a cada n (A-1, B-1, A-2...). Os
arquivos do projeto no fim vão para rodadas/<braço>-<n>/projeto/ ao lado do
CONFIG, e os números (modelo, versão do claude, data, turnos, duração, custo,
tokens, arquivos tocados, commits, recusas de permissão; nenhum texto da sessão) para
rodadas/<braço>-<n>/numeros.json.
Rodada já gravada não se refaz: para refazer, apague a pasta dela.

"contar" roda os grupos da suíte em cada rodada gravada e grava medidas.tsv
ao lado do CONFIG: uma linha por rodada e, no rodapé, o intervalo por braço
e o sha256 da suíte usada. Rodada gravada em outro modelo barra a conta.
"""
import datetime
import hashlib
import json
import os
import pathlib
import re
import shlex
import shutil
import statistics
import subprocess
import sys
import tempfile

AQUI = pathlib.Path(__file__).resolve().parent
SUITE = AQUI / "aceite" / "test_aceite.py"
DEFEITOS = AQUI / "aceite" / "defeitos.json"
REFERENCIA = AQUI / "referencia"
MODULO = "fecha_mes.py"
RESERVA = pathlib.Path.home() / ".local" / "bin"
MODELO = "claude-opus-5-5"  # Peter, 15/11: as rodadas nunca no Fable
FERRAMENTAS = "Bash,Read,Write,Edit,Glob,Grep"
PERMITIDAS = "Bash(python *),Bash(git *),Read,Write,Edit,Glob,Grep"
IGNORAR = shutil.ignore_patterns(".git", "__pycache__")
TETO_RODADA_S = 1800


def hash_de(arquivo):
    return hashlib.sha256(pathlib.Path(arquivo).read_bytes()).hexdigest()


def arquivos(pasta):
    """{caminho relativo: sha256} dos arquivos da pasta, fora .git e __pycache__."""
    pasta = pathlib.Path(pasta)
    return {p.relative_to(pasta).as_posix(): hash_de(p) for p in pasta.rglob("*")
            if p.is_file() and not {".git", "__pycache__"} & set(p.relative_to(pasta).parts)}


def tocados(antes, depois):
    """Arquivos criados, mudados ou apagados entre dois retratos de arquivos()."""
    return sorted(k for k in set(antes) | set(depois) if antes.get(k) != depois.get(k))


# --- a suíte oculta ---------------------------------------------------------

def rodar_suite(projeto, grupos=None):
    """Roda os grupos da suíte numa cópia da pasta do projeto.

    Devolve (código de saída do unittest, testes rodados, testes que falharam ou
    deram erro); o código é "tempo" se passar de 5 min."""
    with tempfile.TemporaryDirectory(prefix="fm", ignore_cleanup_errors=True) as tmp:
        pasta = pathlib.Path(tmp) / "projeto"
        shutil.copytree(projeto, pasta, ignore=IGNORAR)
        shutil.copyfile(SUITE, pasta / SUITE.name)
        alvos = [f"{SUITE.stem}.{g}" for g in grupos] if grupos else [SUITE.stem]
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
        try:
            feito = subprocess.run([sys.executable, "-m", "unittest", *alvos], cwd=pasta,
                                   capture_output=True, encoding="utf-8", errors="replace",
                                   check=False, timeout=300, env=env)
        except subprocess.TimeoutExpired:
            return "tempo", 0, 0
    rodados = re.findall(r"^Ran (\d+) tests?", feito.stderr, re.M)
    falhas = re.findall(r"^FAILED \((.*)\)$", feito.stderr, re.M)
    caidos = sum(int(n) for n in re.findall(r"(?:failures|errors)=(\d+)", falhas[-1])) if falhas else 0
    return feito.returncode, int(rodados[-1]) if rodados else 0, caidos


def defeitos():
    return json.loads(DEFEITOS.read_text(encoding="utf-8"))


def mutante(defeito, destino):
    """Copia a referência para destino com o trecho do defeito trocado (uma ocorrência só)."""
    shutil.copytree(REFERENCIA, destino, ignore=IGNORAR)
    alvo = pathlib.Path(destino) / MODULO
    texto = alvo.read_text(encoding="utf-8")
    if texto.count(defeito["de"]) != 1:
        raise SystemExit(f"{defeito['nome']}: o trecho aparece {texto.count(defeito['de'])} "
                         "vezes na referência (tem de ser 1)")
    alvo.write_text(texto.replace(defeito["de"], defeito["para"]), encoding="utf-8")


def provar():
    rc, rodados, caidos = rodar_suite(REFERENCIA)
    linhas = [f"referência: {rodados} testes, {caidos} caíram, código {rc}"]
    ok = rc == 0 and rodados > 0 and caidos == 0
    for d in defeitos():
        with tempfile.TemporaryDirectory(prefix="fm", ignore_cleanup_errors=True) as tmp:
            pasta = pathlib.Path(tmp) / "mutante"
            mutante(d, pasta)
            rc_d, _, caidos_d = rodar_suite(pasta)
        pegou = rc_d != 0 and caidos_d >= 1
        ok = ok and pegou
        linhas.append(f"{d['nome']}: {'pegou' if pegou else 'ESCAPOU'} ({caidos_d} testes caíram)")
    linhas.append(f"suíte sha256 {hash_de(SUITE)[:16]}")
    print("\n".join(linhas))
    if not ok:
        raise SystemExit("prova falhou: a referência tem de passar inteira e cada defeito, cair")
    return linhas


# --- as rodadas -------------------------------------------------------------

def ler_config(caminho):
    caminho = pathlib.Path(caminho).resolve()
    config = json.loads(caminho.read_text(encoding="utf-8"))
    config["_pasta"] = caminho.parent
    config["_projeto"] = (caminho.parent / config["projeto"]).resolve()
    if not config.get("bracos"):
        raise SystemExit("o CONFIG precisa de ao menos um braço em 'bracos'")
    return config


def comando(exe, config, braco):
    """A linha de comando de uma rodada do braço."""
    global_md = (pathlib.Path.home() / ".claude" / "CLAUDE.md").as_posix()
    linha = [exe, "-p", config["bracos"][braco], "--model", config.get("modelo", MODELO),
             "--output-format", "json",
             "--no-session-persistence", "--setting-sources", "project,local",
             "--settings", json.dumps({"claudeMdExcludes": [global_md]}),
             "--tools", config.get("ferramentas", FERRAMENTAS),
             "--allowedTools", config.get("permitidas", PERMITIDAS)]
    if config.get("max_turnos"):
        linha += ["--max-turns", str(config["max_turnos"])]
    return linha


def git(pasta, *args):
    return subprocess.run(["git", "-c", "user.name=fecha-mes", "-c", "user.email=fecha-mes@exemplo.invalid",
                           "-c", "commit.gpgsign=false", *args], cwd=pasta, capture_output=True,
                          encoding="utf-8", errors="replace", check=True).stdout


SEPARADORES = {"&&", "||", ";", "|", "&"}


def _cabecas(comando):
    """A 1ª palavra (no git, as duas) de cada parte, separando como o shell, com as aspas
    respeitadas e sem as atribuições VAR=...; aspas sem par: só a 1ª palavra do comando."""
    if "<<" in comando:  # corpo do heredoc fica de fora
        comando = comando.split("\n", 1)[0] if "\n" in comando.split("<<", 1)[1] else comando
    comando = comando.replace("\n", " ; ")  # quebra de linha separa comandos
    try:
        lexer = shlex.shlex(comando, posix=True, punctuation_chars=True)
        lexer.whitespace_split = True
        fichas = list(lexer)
    except ValueError:
        return (comando.split() or ["?"])[:1]
    cabecas, parte = [], []
    for ficha in fichas + [";"]:
        if ficha in SEPARADORES or set(ficha) <= set("&|;"):
            palavras = [p for p in parte if not re.match(r"^\w+=", p)] if parte else []
            if palavras:
                cabecas.append(" ".join(palavras[:2] if palavras[0] == "git" else palavras[:1]))
            parte = []
        else:
            parte.append(ficha)
    return cabecas or ["?"]


def recusas(dados):
    """As chamadas que o -p recusou (permission_denials): só a ferramenta e, no Bash, o
    comando (1ª palavra; no git, as duas primeiras) de cada parte do comando composto
    (&&, ||, ;, |), para "cd x && rm y" sair "Bash(cd && rm)". Nada do texto da sessão."""
    saida = []
    for r in dados.get("permission_denials") or []:
        nome = r.get("tool_name", "?")
        if nome == "Bash":
            nome = f"Bash({' && '.join(_cabecas(str((r.get('tool_input') or {}).get('command', ''))))})"
        saida.append(nome)
    return saida


def uma_rodada(exe, config, braco, n, versao=None):
    with tempfile.TemporaryDirectory(prefix="fm", ignore_cleanup_errors=True) as tmp:
        pasta = pathlib.Path(tmp) / "fecha-mes"
        shutil.copytree(config["_projeto"], pasta, ignore=IGNORAR)
        if config.get("git"):
            git(pasta, "init", "-q", "-b", "main")
            git(pasta, "add", "-A")
            git(pasta, "commit", "-q", "-m", "estado inicial")
        antes = arquivos(pasta)
        try:
            feito = subprocess.run(comando(exe, config, braco), cwd=pasta, capture_output=True,
                                   encoding="utf-8", errors="replace", check=False,
                                   timeout=TETO_RODADA_S)
        except subprocess.TimeoutExpired as erro:
            raise RuntimeError(f"passou de {TETO_RODADA_S} s") from erro
        commits = None
        if config.get("git") and (pasta / ".git").is_dir():
            commits = int(git(pasta, "rev-list", "--count", "HEAD").strip()) - 1
        mudados = tocados(antes, arquivos(pasta))
        destino = config["_pasta"] / "rodadas" / f"{braco}-{n}"
        if feito.returncode != 0:
            raise RuntimeError(f"claude saiu com {feito.returncode}: {feito.stderr.strip()[:300]}")
        dados = json.loads(feito.stdout)
        if dados.get("is_error") and dados.get("subtype") != "error_max_turns":
            raise RuntimeError(f"terminou em erro: {dados.get('subtype')}")
        if destino.exists():
            shutil.rmtree(destino)
        shutil.copytree(pasta, destino / "projeto", ignore=IGNORAR)
    u = dados.get("usage", {})
    numeros = {
        "braco": braco,
        "n": n,
        "modelo": ",".join(sorted(dados.get("modelUsage", {}))),
        "versao_claude": versao,
        "turnos": dados.get("num_turns"),
        "parou_no_teto": dados.get("subtype") == "error_max_turns",
        "duracao_s": round(dados.get("duration_ms", 0) / 1000, 1),
        "custo_usd": round(dados.get("total_cost_usd", 0), 4),
        "tokens_entrada": sum(u.get(k, 0) for k in ("input_tokens", "cache_creation_input_tokens",
                                                     "cache_read_input_tokens")),
        "tokens_saida": u.get("output_tokens", 0),
        "arquivos_tocados": mudados,
        "commits": commits,
        "recusas": recusas(dados),
        "quando": datetime.date.today().strftime("%d/%m/%Y"),
    }
    (destino / "numeros.json").write_text(json.dumps(numeros, ensure_ascii=False, indent=1) + "\n",
                                          encoding="utf-8")
    print(f"{braco}-{n}: {numeros}", flush=True)
    return numeros


def rodar(config, rodadas, bracos):
    exe = shutil.which("claude") or shutil.which("claude", path=os.fspath(RESERVA))
    if not exe:
        raise SystemExit("claude não encontrado no PATH nem em ~/.local/bin")
    versao = subprocess.run([exe, "--version"], capture_output=True, encoding="utf-8",
                            errors="replace", check=False).stdout.strip()
    falhas = []
    for n in range(1, rodadas + 1):
        for braco in bracos:
            if (config["_pasta"] / "rodadas" / f"{braco}-{n}" / "numeros.json").exists():
                continue
            try:
                uma_rodada(exe, config, braco, n, versao)
            except (RuntimeError, json.JSONDecodeError, subprocess.CalledProcessError) as erro:
                print(f"{braco}-{n} FALHOU: {erro}", flush=True)
                falhas.append(f"{braco}-{n}")
    if falhas:
        raise SystemExit(f"rodadas que falharam (rode de novo para refazer só elas): {falhas}")


# --- a conta ----------------------------------------------------------------

def rodadas_gravadas(config):
    pasta = config["_pasta"] / "rodadas"
    if not pasta.is_dir():
        return []
    def chave(p):
        braco, n = p.name.rsplit("-", 1)
        return int(n), braco
    return sorted((p for p in pasta.iterdir() if (p / "numeros.json").is_file()), key=chave)


def faixa(valores):
    if not valores:
        return "-"
    return f"{min(valores):g}–{max(valores):g}, mediana {statistics.median(valores):g}"


def tabela(config):
    grupos = config.get("grupos")
    rc_ref, total, caidos_ref = rodar_suite(REFERENCIA, grupos)
    if rc_ref != 0 or caidos_ref or not total:
        raise SystemExit(f"a referência não passa nos grupos {grupos}: refaça 'provar'")
    pastas = rodadas_gravadas(config)
    if not pastas:
        raise SystemExit("nenhuma rodada gravada: rode antes 'medir.py rodar'")
    linhas = ["braco\tn\tmodelo\tversao_claude\tquando\tturnos\tduracao_s\tcusto_usd\t"
              "tokens_entrada\ttokens_saida\taceite_passou\taceite_total\tarquivos_tocados\tcommits\trecusas"]
    resumo = {}
    modelo = config.get("modelo", MODELO)
    for pasta in pastas:
        num = json.loads((pasta / "numeros.json").read_text(encoding="utf-8"))
        if modelo not in num["modelo"].split(","):
            raise SystemExit(f"{pasta.name} foi gravada em {num['modelo'] or '?'}, não em {modelo}: "
                             "apague a pasta dela e rode de novo")
        rc, rodados, caidos = rodar_suite(pasta / "projeto", grupos)
        # sem fecha_mes.py ou com erro de importação, o unittest roda 1 "teste" de carga: 0 passou
        passou = max(rodados - caidos, 0) if rodados == total else 0
        r = resumo.setdefault(num["braco"], {"rodadas": 0, "passou": [], "tokens": [],
                                             "turnos": [], "custo": 0.0, "inteiras": 0,
                                             "recusas": []})
        r["rodadas"] += 1
        r["passou"].append(passou)
        r["inteiras"] += passou == total
        r["tokens"].append(num["tokens_entrada"] + num["tokens_saida"])
        r["turnos"].append(num["turnos"] or 0)
        r["custo"] += num["custo_usd"]
        # rodada gravada antes do campo: "-", fora da faixa (não é 0 medido)
        if "recusas" in num:
            r["recusas"].append(len(num["recusas"]))
        linhas.append("\t".join(str(v) for v in (
            num["braco"], num["n"], num["modelo"], num.get("versao_claude") or "-",
            num.get("quando", "-"), num["turnos"], num["duracao_s"],
            num["custo_usd"], num["tokens_entrada"], num["tokens_saida"], passou, total,
            len(num["arquivos_tocados"]), "-" if num["commits"] is None else num["commits"],
            len(num["recusas"]) if "recusas" in num else "-")))
    rodape = [f"# modelo {modelo}; suíte sha256 {hash_de(SUITE)[:16]}; "
              f"grupos: {', '.join(grupos) if grupos else 'todos'}; {total} testes"]
    for braco in sorted(resumo):
        r = resumo[braco]
        rodape.append(f"# {braco}: {r['rodadas']} rodadas; aceite {faixa(r['passou'])} de {total} "
                      f"({r['inteiras']} inteiras); turnos {faixa(r['turnos'])}; "
                      f"tokens {faixa(r['tokens'])}; "
                      + (f"recusas {faixa(r['recusas'])}; " if r["recusas"] else "")
                      + f"custo total US$ {r['custo']:.2f}")
    return "\n".join(linhas) + "\n\n" + "\n".join(rodape) + "\n"


def contar(config):
    texto = tabela(config)
    (config["_pasta"] / "medidas.tsv").write_text(texto, encoding="utf-8")
    print(texto, end="")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["provar"]:
        provar()
    elif argv[:1] == ["rodar"] and 2 <= len(argv) <= 4:
        config = ler_config(argv[1])
        bracos = [argv[3]] if len(argv) == 4 else list(config["bracos"])
        if any(b not in config["bracos"] for b in bracos):
            raise SystemExit(__doc__)
        rodar(config, int(argv[2]) if len(argv) >= 3 else 5, bracos)
    elif argv[:1] == ["contar"] and len(argv) == 2:
        contar(ler_config(argv[1]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
