"""Roda os defeitos plantados (mutantes) contra a suíte do projeto.

Uso:
    python mutantes/rodar.py          roda todos (m01 a m10)
    python mutantes/rodar.py m03      roda um só e mostra a saída do unittest

Cada mNN.txt tem 4 linhas: "arquivo: ...", "o que muda: ...", "- <linha original>"
e "+ <linha trocada>", com o recuo. Antes dos defeitos, a suíte roda numa cópia do
projeto sem defeito: se não sair 0, nada conta. Cada defeito vai numa cópia nova;
linha original ausente ou repetida, ou arquivo que não compila, é "inválido", nunca
"pego". Código do unittest: 0 = sobrevive, 1 = pego, tempo esgotado = pego (tempo),
outro (o 5 é "nenhum teste rodou") = inválido.
Saída: 0 se todos forem pegos, 1 se algum sobreviver, 2 se a suíte estiver vermelha
no código certo ou algum defeito for inválido.
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

AQUI = pathlib.Path(__file__).resolve().parent
PROJETO = AQUI.parent
TEMPO_S = 60
FALHOU = re.compile(r"FAILED \(([^)]*)\)")
CONTA = re.compile(r"(?:failures|errors)=(\d+)")


def copiar(destino):
    """Copia o projeto sem .git/, sem mutantes/ e sem __pycache__."""
    shutil.copytree(PROJETO, destino,
                    ignore=shutil.ignore_patterns(".git", "mutantes", "__pycache__"))


def unittest_em(pasta):
    """(código, saída) do python -m unittest na pasta; código "tempo" se passar de TEMPO_S."""
    try:
        feito = subprocess.run([sys.executable, "-B", "-X", "utf8", "-m", "unittest"],
                               cwd=pasta, capture_output=True, encoding="utf-8",
                               errors="replace", timeout=TEMPO_S, check=False)
    except subprocess.TimeoutExpired:
        return "tempo", ""
    return feito.returncode, feito.stdout + feito.stderr


def quantos_falharam(saida):
    """Testes que falharam ou deram erro, da linha FAILED (failures=N, errors=M)."""
    achado = FALHOU.search(saida)
    return sum(int(n) for n in CONTA.findall(achado.group(1))) if achado else 0


def ler_defeito(caminho):
    """(arquivo, o que muda, linha original, linha trocada); ValueError se fora do formato."""
    linhas = caminho.read_bytes().decode("utf-8").splitlines()
    formato = (len(linhas) == 4 and linhas[0].startswith("arquivo: ")
               and linhas[1].startswith("o que muda: ")
               and linhas[2].startswith("- ") and linhas[3].startswith("+ "))
    if not formato:
        raise ValueError("formato: arquivo, o que muda, - linha, + linha")
    arquivo = linhas[0][len("arquivo: "):].strip()
    partes = pathlib.PurePosixPath(arquivo).parts
    if not arquivo or pathlib.PurePath(arquivo).is_absolute() or ".." in partes:
        raise ValueError(f"arquivo fora do projeto: {arquivo!r}")
    return arquivo, linhas[1][len("o que muda: "):].strip(), linhas[2][2:], linhas[3][2:]


def aplicar(pasta, arquivo, original, trocada):
    """Troca a linha original (uma vez só no arquivo) e confere que compila."""
    alvo = pasta / arquivo
    if not alvo.is_file():
        raise ValueError(f"{arquivo} não existe")
    linhas = alvo.read_bytes().decode("utf-8").splitlines(keepends=True)
    achadas = [i for i, linha in enumerate(linhas) if linha.rstrip("\r\n") == original]
    if len(achadas) != 1:
        raise ValueError(f"a linha original aparece {len(achadas)} vezes (tem de ser 1)")
    i = achadas[0]
    linhas[i] = trocada + linhas[i][len(original):]
    novo = "".join(linhas)
    if arquivo.endswith(".py"):
        try:
            compile(novo, arquivo, "exec")
        except SyntaxError as erro:
            raise ValueError(f"não compila: {erro.msg}") from None
    alvo.write_bytes(novo.encode("utf-8"))


def rodar_um(nome):
    """(estado, linha impressa, saída do unittest) de um defeito, numa cópia nova."""
    with tempfile.TemporaryDirectory(prefix="mut", ignore_cleanup_errors=True) as tmp:
        pasta = pathlib.Path(tmp) / "projeto"
        copiar(pasta)
        try:
            arquivo, _, original, trocada = ler_defeito(AQUI / f"{nome}.txt")
            aplicar(pasta, arquivo, original, trocada)
        except (OSError, ValueError) as erro:
            return "inválido", f"{nome} inválido ({erro})", ""
        codigo, saida = unittest_em(pasta)
    if codigo == "tempo":
        return "pego", f"{nome} pego (tempo)", saida
    if codigo == 0:
        return "sobrevive", f"{nome} sobrevive", saida
    if codigo == 1:
        n = quantos_falharam(saida)
        return "pego", f"{nome} pego ({n} teste{'' if n == 1 else 's'})", saida
    return "inválido", f"{nome} inválido (unittest saiu com {codigo})", saida


def main(argv):
    nomes = sorted(p.stem for p in AQUI.glob("m[0-9][0-9].txt"))
    um_so = bool(argv)
    if um_so:
        if argv[0] not in nomes:
            print(f"defeito não encontrado: {argv[0]}")
            return 2
        nomes = [argv[0]]
    with tempfile.TemporaryDirectory(prefix="mut", ignore_cleanup_errors=True) as tmp:
        pasta = pathlib.Path(tmp) / "projeto"
        copiar(pasta)
        codigo, saida = unittest_em(pasta)
    if codigo != 0:
        print("suíte vermelha no código certo")
        if um_so:
            print(saida.rstrip())
        return 2
    estados = []
    for nome in nomes:
        estado, linha, saida = rodar_um(nome)
        print(linha)
        if um_so and saida:
            print(saida.rstrip())
        estados.append(estado)
    pegos, invalidos = estados.count("pego"), estados.count("inválido")
    print(f"pegos: {pegos} de {len(estados)}")
    if invalidos:
        print(f"inválidos: {invalidos}")
        return 2
    return 0 if pegos == len(estados) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
