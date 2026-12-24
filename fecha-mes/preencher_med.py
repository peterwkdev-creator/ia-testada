"""Preenche os marcadores <MEDnn: chave> de um roteiro pelos números do medidas.tsv.

Uso:
  python preencher_med.py --tsv fecha-mes/39-plan-mode/medidas.tsv \
      --marcadores fecha-mes/39-plan-mode/marcadores.tsv \
      roteiro.md narracao.txt legenda.md [--escrever] [--fala | --tela]

O marcador é o dos rascunhos da EST: "<MED39: arquivos rodadas>" (só com
dois-pontos; "Fonte: MED39" fica como está). O arquivo de marcadores (TSV,
"#" é comentário) diz, por chave, a conta sobre as LINHAS DE DADOS do tsv:

  chave<TAB>conta<TAB>nota (opcional)

Contas (filtros col=valor separados por ";"; g=f põe o extenso no feminino;
re=<regex> pega o 1º grupo, ou o casamento inteiro, do valor):
  n(filtros)                  linhas que passam no filtro
  contar(col=v; filtros)      linhas com col == v (col!=v também vale)
  fracao(col=v; filtros)      "k de n" (na fala: "cinco de cinco")
  mediana|minimo|maximo|soma(col; filtros)
  faixa(col; filtros)         "mín a máx" (um só valor se forem iguais)
  unico(col; filtros)         o valor, se for o mesmo em todas as linhas
  texto: <literal>            valor fora do tsv (frase, hash, leitura cega);
                              a nota diz a fonte

Regras (post 39, 23/12): marcador sem valor, coluna inexistente ou célula
vazia/"-" é erro e nada se grava. As linhas "#" do tsv (o resumo) ficam de
fora: o resumo soma tokens de entrada e de saída, e o post cita
tokens_entrada; "tokens" sozinho não é coluna e falha.
Na fala (narracao*.txt, ou --fala), inteiros saem por extenso ("cinco de
cinco"); na tela, em algarismos, com vírgula decimal ("46,0").
Sem --escrever, grava <nome>.med<ext> ao lado; com ele, sobrescreve.
Imprime a tabela marcador -> valor -> origem (linhas do tsv).
"""
import argparse
import re
import statistics
import sys
from pathlib import Path

MARCADOR = re.compile(r"<MED(\d+):\s*([^<>]+?)\s*>")
CONTA = re.compile(r"^(\w+)\((.*)\)$")
UNID = ["zero", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove",
        "dez", "onze", "doze", "treze", "catorze", "quinze", "dezesseis", "dezessete",
        "dezoito", "dezenove"]
DEZ = ["", "", "vinte", "trinta", "quarenta", "cinquenta", "sessenta", "setenta",
       "oitenta", "noventa"]
CEM = ["", "cento", "duzentos", "trezentos", "quatrocentos", "quinhentos", "seiscentos",
       "setecentos", "oitocentos", "novecentos"]


class Erro(Exception):
    pass


def extenso(n, fem=False):
    if n < 0:
        return "menos " + extenso(-n, fem)
    if n >= 1_000_000:
        raise Erro(f"extenso só até 999.999 ({n})")
    if n >= 1000:
        mil, resto = divmod(n, 1000)
        cab = "mil" if mil == 1 else extenso(mil, fem) + " mil"
        if not resto:
            return cab
        liga = " e " if resto < 100 or resto % 100 == 0 else " "
        return cab + liga + extenso(resto, fem)
    if n == 100:
        return "cem"
    c, r = divmod(n, 100)
    partes = []
    if c:
        partes.append(CEM[c].replace("os", "as") if fem and c > 1 else CEM[c])
    if r or not c:
        if r < 20:
            p = UNID[r]
        else:
            d, u = divmod(r, 10)
            p = DEZ[d] + (" e " + UNID[u] if u else "")
        if fem:
            p = re.sub(r"\bum$", "uma", p)
            p = re.sub(r"\bdois$", "duas", p)
        partes.append(p)
    return " e ".join(partes)


def ler_tsv(caminho):
    linhas = Path(caminho).read_text(encoding="utf-8").splitlines()
    cab, dados = None, []
    for i, l in enumerate(linhas, 1):
        if not l.strip() or l.startswith("#"):
            continue
        campos = l.split("\t")
        if cab is None:
            cab = campos
            continue
        dados.append((i, dict(zip(cab, campos))))
    if cab is None:
        raise Erro(f"{caminho}: sem cabeçalho")
    return cab, dados


def ler_marcadores(caminho):
    mapa = {}
    for i, l in enumerate(Path(caminho).read_text(encoding="utf-8").splitlines(), 1):
        if not l.strip() or l.startswith("#"):
            continue
        campos = l.split("\t")
        if len(campos) < 2 or not campos[1].strip():
            raise Erro(f"{caminho} l.{i}: chave sem conta")
        chave = campos[0].strip()
        if chave in mapa:
            raise Erro(f"{caminho} l.{i}: chave repetida {chave!r}")
        mapa[chave] = (campos[1].strip(), campos[2].strip() if len(campos) > 2 else "", i)
    return mapa


def numero(v):
    try:
        return float(v)
    except ValueError:
        return None


def linhas_txt(nums):
    nums = sorted(nums)
    if not nums:
        return "nenhuma linha"
    faixas, ini, ant = [], nums[0], nums[0]
    for n in nums[1:] + [None]:
        if n is not None and n == ant + 1:
            ant = n
            continue
        faixas.append(f"{ini}" if ini == ant else f"{ini}-{ant}")
        if n is not None:
            ini = ant = n
    return "l." + ",".join(faixas)


class Conta:
    def __init__(self, cab, dados, tsv_nome):
        self.cab, self.dados, self.tsv = cab, dados, tsv_nome

    def coluna(self, col):
        if col not in self.cab:
            dica = " (o resumo '#' soma entrada e saída; use tokens_entrada)" if "token" in col else ""
            raise Erro(f"coluna inexistente {col!r}{dica}")
        return col

    def filtrar(self, filtros):
        out = self.dados
        for col, op, v in filtros:
            self.coluna(col)
            out = [(i, d) for i, d in out if (d[col] == v) == (op == "=")]
        if not out:
            raise Erro(f"filtro {filtros} não pega nenhuma linha")
        return out

    def valores(self, col, linhas):
        self.coluna(col)
        for i, d in linhas:
            if d[col].strip() in ("", "-"):
                raise Erro(f"célula vazia: {self.tsv} l.{i}, coluna {col}")
        return [d[col] for _, d in linhas]

    def avaliar(self, conta):
        """Devolve (valor, eh_inteiro, origem, opções)."""
        if conta.startswith("texto:"):
            return conta[len("texto:"):].strip(), False, "texto (fora do tsv)", {}
        m = CONTA.match(conta)
        if not m:
            raise Erro(f"conta não entendida: {conta!r}")
        f, args = m.group(1), [a.strip() for a in m.group(2).split(";") if a.strip()]
        opc, filtros, posicional = {}, [], []
        for a in args:
            mm = re.match(r"^(\w+)\s*(!=|=)\s*(.*)$", a)
            if mm and mm.group(1) in ("g", "re"):
                opc[mm.group(1)] = mm.group(3)
            elif mm:
                filtros.append((mm.group(1), mm.group(2), mm.group(3)))
            else:
                posicional.append(a)
        if f in ("contar", "fracao"):
            if not filtros:
                raise Erro(f"{f} pede col=valor")
            cond, filtros = filtros[0], filtros[1:]
            base = self.filtrar(filtros)
            self.valores(cond[0], base)
            sim = [(i, d) for i, d in base if (d[cond[0]] == cond[2]) == (cond[1] == "=")]
            origem = f"{self.tsv} {linhas_txt([i for i, _ in base])}, {cond[0]}{cond[1]}{cond[2]}"
            if f == "contar":
                return len(sim), True, origem, opc
            return (len(sim), len(base)), True, origem, opc
        base = self.filtrar(filtros)
        origem = f"{self.tsv} {linhas_txt([i for i, _ in base])}"
        if f == "n":
            return len(base), True, origem, opc
        if len(posicional) != 1:
            raise Erro(f"{f} pede uma coluna: {conta!r}")
        col = posicional[0]
        vals = self.valores(col, base)
        origem += f", coluna {col}"
        if "re" in opc:
            achados = []
            for v in vals:
                r = re.search(opc["re"], v)
                if not r:
                    raise Erro(f"re={opc['re']!r} não casa com {v!r}")
                achados.append(r.group(1) if r.groups() else r.group(0))
            vals = achados
        if f == "unico":
            if len(set(vals)) != 1:
                raise Erro(f"unico({col}) com valores diferentes: {sorted(set(vals))}")
            return vals[0], False, origem, opc
        nums = [numero(v) for v in vals]
        if None in nums:
            raise Erro(f"{f}({col}) com valor não numérico: {vals}")
        if f == "faixa":
            lo, hi = vals[nums.index(min(nums))], vals[nums.index(max(nums))]
            return (lo if lo == hi else (lo, hi)), False, origem, opc
        if f in ("minimo", "maximo"):
            return vals[nums.index((min if f == "minimo" else max)(nums))], False, origem, opc
        if f in ("mediana", "soma"):
            r = statistics.median(nums) if f == "mediana" else sum(nums)
            inteiro = float(r).is_integer() and all(v.lstrip("-").isdigit() for v in vals)
            return (int(r) if inteiro else r), inteiro, origem, opc
        raise Erro(f"conta desconhecida: {f}")


def formatar(valor, fala, opc):
    fem = opc.get("g") == "f"

    def um(v):
        if isinstance(v, int):
            return extenso(v, fem) if fala else str(v)
        if isinstance(v, float):
            v = repr(v)
        if re.fullmatch(r"-?\d+", v):
            return extenso(int(v), fem) if fala else v
        if re.fullmatch(r"-?\d+\.\d+", v):
            return v.replace(".", ",")
        return v

    if isinstance(valor, tuple) and len(valor) == 2 and all(isinstance(x, int) for x in valor):
        return f"{um(valor[0])} de {um(valor[1])}"
    if isinstance(valor, tuple):
        return f"{um(valor[0])} a {um(valor[1])}"
    return um(valor)


def preencher(texto, mapa, conta, fala, med=None):
    """Devolve (texto novo, tabela [(chave, valor, origem)]). Erro se faltar valor."""
    faltam, tabela, cache = [], [], {}
    for m in MARCADOR.finditer(texto):
        num, chave = m.group(1), m.group(2)
        if med is not None and num != str(med):
            faltam.append(f"<MED{num}: {chave}> (não é MED{med})")
        elif chave not in mapa:
            faltam.append(f"<MED{num}: {chave}>")
    if faltam:
        raise Erro("marcador sem valor: " + "; ".join(sorted(set(faltam))))

    def troca(m):
        chave = m.group(2)
        if chave not in cache:
            spec, nota, lm = mapa[chave]
            try:
                valor, _, origem, opc = conta.avaliar(spec)
            except Erro as e:
                raise Erro(f"<MED{m.group(1)}: {chave}> (marcadores l.{lm}): {e}") from None
            txt = formatar(valor, fala, opc)
            cache[chave] = txt
            tabela.append((chave, txt, origem + (f" — {nota}" if nota else "")))
        return cache[chave]

    return MARCADOR.sub(troca, texto), tabela


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tsv", required=True)
    ap.add_argument("--marcadores", required=True)
    ap.add_argument("--med", help="número do MED esperado (outro número é erro)")
    ap.add_argument("--escrever", action="store_true", help="sobrescreve o arquivo")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--fala", action="store_true", help="extenso em todos")
    g.add_argument("--tela", action="store_true", help="algarismos em todos")
    ap.add_argument("arquivos", nargs="+")
    a = ap.parse_args(argv)
    try:
        cab, dados = ler_tsv(a.tsv)
        conta = Conta(cab, dados, Path(a.tsv).name)
        mapa = ler_marcadores(a.marcadores)
        saidas = []
        for arq in a.arquivos:  # tudo conferido antes de gravar qualquer arquivo
            p = Path(arq)
            fala = a.fala or (not a.tela and p.name.startswith("narracao"))
            orig = p.read_bytes().decode("utf-8")
            novo, tabela = preencher(orig, mapa, conta, fala, a.med)
            destino = p if a.escrever else p.with_name(p.stem + ".med" + p.suffix)
            saidas.append((p, destino, novo, tabela, fala))
    except Erro as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 2
    for p, destino, novo, tabela, fala in saidas:
        print(f"== {p.name} ({'fala, extenso' if fala else 'tela'}) -> {destino.name}")
        for chave, valor, origem in tabela:
            print(f"  {chave}\t{valor}\t{origem}")
        if not tabela:
            print("  (nenhum marcador)")
        destino.write_bytes(novo.encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
