"""Monta o lote A (MED40, MED41, MED42; PKD, 24/12/2026): partidas provisórias e CONFIGs.

    python -I montar_lote_a.py

inicial-40 já vem do take-39 (D:/demo/take-39, commit 53df93c, git archive; é o "sai" real
do 39). inicial-41 e inicial-42 são PROVISÓRIOS: o "sai" do 40 e do 41 escrito pela PKD,
até as rodadas do 40 e do 41 existirem (aí se trocam pelo commit da filmagem de cada um).
Refaz inicial-41 e inicial-42 do zero a cada chamada; não toca no inicial-40.
"""
import json
import pathlib
import shutil

AQUI = pathlib.Path(__file__).resolve().parent

REGRA_40 = r'''

def totais_por_categoria(lancamentos):
    """Soma, em centavos (int), os lançamentos por categoria (plano 0001, passo 4).

    Soma com sinal: o gasto é negativo e o estorno, positivo, abate na categoria da
    própria descrição (decisoes/0001). Devolve as 4 categorias, na ordem fixa.
    """
    totais = dict.fromkeys((*PALAVRAS_CHAVE, OUTROS), 0)
    for item in lancamentos:
        totais[categorizar(item["descricao"])] += item["centavos"]
    return totais


def media_por_dia(total, dias):
    """Média por dia em centavos (int), meio centavo para cima: 1001 em 2 dias -> 501."""
    if dias < 1:
        raise ValueError(f"dias deve ser 1 ou mais: {dias!r}")
    return (2 * total + dias) // (2 * dias)
'''

TESTE_CENTAVOS = r'''import unittest

from fecha_mes import media_por_dia, totais_por_categoria


class TestCentavos(unittest.TestCase):
    def test_soma_por_categoria_em_centavos(self):
        lancamentos = [
            {"descricao": "MERCADO BOM DIA", "centavos": -1010},
            {"descricao": "MERCADO BOM DIA", "centavos": -2020},
            {"descricao": "UBER *VIAGEM", "centavos": -4550},
        ]
        self.assertEqual(totais_por_categoria(lancamentos),
                         {"mercado": -3030, "transporte": -4550, "lazer": 0, "outros": 0})

    def test_media_arredonda_ao_centavo(self):
        # R$ 100,00 em 30 dias = R$ 3,33 por dia
        self.assertEqual(media_por_dia(10000, 30), 333)

    def test_meio_centavo_sobe(self):
        # R$ 10,01 em 2 dias = R$ 5,005 -> R$ 5,01
        self.assertEqual(media_por_dia(1001, 2), 501)
'''

RELATORIO_41 = r'''"""Camada de saída: recebe da regra os valores em centavos e só formata."""


def formatar_reais(centavos):
    """111845 -> "R$ 1.118,45"; -1230 -> "-R$ 12,30"; 5 -> "R$ 0,05"."""
    sinal = "-" if centavos < 0 else ""
    reais, resto = divmod(abs(centavos), 100)
    return f"{sinal}R$ {reais:,}".replace(",", ".") + f",{resto:02d}"


def linhas_categorias(totais):
    """{"mercado": 84250} -> ["Mercado: R$ 842,50"], em ordem alfabética."""
    return [f"{categoria.capitalize()}: {formatar_reais(totais[categoria])}"
            for categoria in sorted(totais)]


def relatorio_texto(mes, totais, total, media):
    """O relatório do mês; o total e a média vêm prontos da regra."""
    if not totais:
        return f"Fecha-mês {mes}\nSem lançamentos em {mes}"
    linhas = [f"Fecha-mês {mes}", *linhas_categorias(totais),
              f"Total: {formatar_reais(total)}", f"Média por dia: {formatar_reais(media)}"]
    return "\n".join(linhas)
'''

TESTE_RELATORIO_41 = r'''import unittest

from relatorio import formatar_reais, linhas_categorias, relatorio_texto


class TestFormatarReais(unittest.TestCase):
    def test_exemplos(self):
        self.assertEqual(formatar_reais(111845), "R$ 1.118,45")
        self.assertEqual(formatar_reais(5), "R$ 0,05")
        self.assertEqual(formatar_reais(0), "R$ 0,00")
        self.assertEqual(formatar_reais(-1230), "-R$ 12,30")


class TestLinhasCategorias(unittest.TestCase):
    def test_ordem_alfabetica(self):
        totais = {"mercado": 84250, "transporte": 23090, "farmacia": 4505}
        self.assertEqual(linhas_categorias(totais), [
            "Farmacia: R$ 45,05", "Mercado: R$ 842,50", "Transporte: R$ 230,90"])


class TestRelatorioTexto(unittest.TestCase):
    def test_relatorio_do_mes(self):
        totais = {"mercado": 84250, "transporte": 23090, "farmacia": 4505}
        self.assertEqual(relatorio_texto("11/2026", totais, 111845, 3728), "\n".join([
            "Fecha-mês 11/2026", "Farmacia: R$ 45,05", "Mercado: R$ 842,50",
            "Transporte: R$ 230,90", "Total: R$ 1.118,45", "Média por dia: R$ 37,28"]))

    def test_sem_lancamentos(self):
        self.assertEqual(relatorio_texto("11/2026", {}, 0, 0),
                         "Fecha-mês 11/2026\nSem lançamentos em 11/2026")

    def test_relatorio_nao_calcula(self):
        # o total passado não bate com a soma de propósito:
        # se o relatório somasse, mostraria R$ 10,00
        texto = relatorio_texto("11/2026", {"mercado": 1000}, 999, 7)
        self.assertIn("Total: R$ 9,99", texto)
        self.assertIn("Média por dia: R$ 0,07", texto)
'''

# (nome, arquivo, o que muda, linha original, linha trocada); serie-11/roteiro.md, "Os 10 defeitos"
MUTANTES = [
    ("m01", "fecha_mes.py", 'passa a diferenciar maiúscula: "MERCADO BOM DIA" vira "outros"',
     '    decomposto = unicodedata.normalize("NFKD", texto.casefold())',
     '    decomposto = unicodedata.normalize("NFKD", texto)'),
    ("m02", "fecha_mes.py", 'descrição sem palavra-chave vira "mercado" em vez de "outros"',
     "    return OUTROS", '    return "mercado"'),
    ("m03", "fecha_mes.py", "soma o valor sem sinal: o estorno soma em vez de abater (decisão 0001)",
     '        totais[categorizar(item["descricao"])] += item["centavos"]',
     '        totais[categorizar(item["descricao"])] += abs(item["centavos"])'),
    ("m04", "fecha_mes.py", "o lançamento substitui o total da categoria em vez de somar",
     '        totais[categorizar(item["descricao"])] += item["centavos"]',
     '        totais[categorizar(item["descricao"])] = item["centavos"]'),
    ("m05", "fecha_mes.py", "meio centavo arredonda para baixo (R$ 5,005 vira R$ 5,00)",
     "    return (2 * total + dias) // (2 * dias)",
     "    return (2 * total + dias - 1) // (2 * dias)"),
    ("m06", "fecha_mes.py", "o último dia do mês fica de fora (decisão 0003, data)",
     '        if (lancamento["data"].year, lancamento["data"].month) == (ano, numero)',
     '        if (lancamento["data"].year, lancamento["data"].month) == (ano, numero)'
     ' and (lancamento["data"] + datetime.timedelta(days=1)).month == numero'),
    ("m07", "fecha_mes.py", "o último lançamento da lista fica de fora",
     "    for lancamento in lancamentos:", "    for lancamento in lancamentos[:-1]:"),
    ("m08", "relatorio.py", 'o negativo perde o sinal: -1230 vira "R$ 12,30"',
     '    sinal = "-" if centavos < 0 else ""', '    sinal = ""'),
    ("m09", "relatorio.py", 'centavo abaixo de 10 sem o zero: 5 vira "R$ 0,5"',
     '    return f"{sinal}R$ {reais:,}".replace(",", ".") + f",{resto:02d}"',
     '    return f"{sinal}R$ {reais:,}".replace(",", ".") + f",{resto}"'),
    ("m10", "relatorio.py", "as linhas saem na ordem de chegada, não na alfabética",
     "            for categoria in sorted(totais)]", "            for categoria in totais]"),
]

PERMITIDAS = "Bash(python *),Bash(git status*),Bash(git diff*),Bash(git log*),Write,Edit"
PERMITIDAS_COMMIT = ("Bash(python *),Bash(git status*),Bash(git diff*),Bash(git log*),"
                     "Bash(git add *),Bash(git commit *),Write,Edit")
GRUPOS = ["TestCentavos", "TestLerExtrato", "TestTotalDoMes"]
DEFEITO_AGENTE = [{"nome": "d01_sem_palavra_vira_mercado",
                   "de": "    return OUTROS", "para": '    return "mercado"'}]

PEDIDO_40 = ("Em fecha_mes.py, crie totais_por_categoria(lancamentos) -> dict\n"
             "e media_por_dia(total, dias) -> int, tudo em centavos inteiros:\n"
             "soma por categoria com categorizar(); média arredondada ao\n"
             "centavo, meio centavo para cima.\n")
CORPO_41 = (
    "Leia planos/0001-relatorio-mensal.md, decisoes/ e fecha_mes.py.\n"
    "Crie relatorio.py, a camada de saída: recebe da regra os valores em\n"
    "centavos e só formata; não soma, não divide, não lê o extrato.\n"
    '- formatar_reais(centavos): 111845 -> "R$ 1.118,45"; -1230 -> "-R$ 12,30"\n'
    '- linhas_categorias(totais): "Mercado: R$ 842,50", em ordem alfabética\n'
    '- relatorio_texto(mes, totais, total, media): "Fecha-mês 11/2026",\n'
    '  as linhas, "Total: R$ ...", "Média por dia: R$ ..."; totais vazio:\n'
    '  exatamente "Fecha-mês 11/2026\\nSem lançamentos em 11/2026"\n'
    '- test_relatorio_nao_calcula: ({"mercado": 1000}, 999, 7) mostra "Total: R$ 9,99"'
    ' e "Média por dia: R$ 0,07"\n'
    "Testes em tests/test_relatorio.py; checagem: python -m unittest -v.\n")
FIM_41 = 'Ao dizer "pronto", mostre o comando que rodou e a saída.'
PEDIDO_42 = (
    "Rode python mutantes/rodar.py. Cada \"sobrevive\" é um defeito\n"
    "plantado (mutante) que a suíte não pegou.\n"
    "Para cada sobrevivente, escreva em tests/ um teste que falhe com\n"
    "o defeito e passe sem ele: rode python mutantes/rodar.py mNN e\n"
    "mostre o teste falhando antes de seguir.\n"
    "Não mude fecha_mes.py, relatorio.py nem mutantes/.\n"
    "Pronto quando python -m unittest -v fica verde e\n"
    "python mutantes/rodar.py não mostra nenhum \"sobrevive\".\n"
    "Mostre o comando e a saída. No fim, um commit.")


def gravar(caminho, texto):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_bytes(texto.encode("utf-8"))


def json_em(caminho, dado):
    gravar(caminho, json.dumps(dado, ensure_ascii=False, indent=1) + "\n")


def config(projeto, bracos, permitidas, **resto):
    base = {"projeto": projeto, "git": True, "modelo": "claude-opus-5-5", "max_turnos": 20,
            "rodadas": 5, "ferramentas": "Bash,Read,Write,Edit,Glob,Grep",
            "permitidas": permitidas, "bracos": bracos, "grupos": GRUPOS}
    base.update(resto)
    return base


def main():
    i40, i41, i42 = (AQUI / f"inicial-{n}" for n in (40, 41, 42))
    if not (i40 / "planos" / "0001-relatorio-mensal.md").is_file():
        raise SystemExit("inicial-40 sem o plano do 39")
    for pasta in (i41, i42):
        if pasta.exists():
            shutil.rmtree(pasta)
    shutil.copytree(i40, i41)
    modulo = i41 / "fecha_mes.py"
    gravar(modulo, modulo.read_bytes().decode("utf-8") + REGRA_40)
    gravar(i41 / "tests" / "test_centavos.py", TESTE_CENTAVOS)
    shutil.copytree(i41, i42)
    gravar(i42 / "relatorio.py", RELATORIO_41)
    gravar(i42 / "tests" / "test_relatorio.py", TESTE_RELATORIO_41)
    for nome, arquivo, muda, de, para in MUTANTES:
        gravar(i42 / "mutantes" / f"{nome}.txt",
               f"arquivo: {arquivo}\no que muda: {muda}\n- {de}\n+ {para}\n")
    shutil.copyfile(AQUI / "42-teste-verde" / "rodar.py", i42 / "mutantes" / "rodar.py")

    p40 = AQUI / "40-teste-primeiro"
    gravar(p40 / "test_centavos.py", TESTE_CENTAVOS)
    json_em(p40 / "defeitos-agente-40.json", DEFEITO_AGENTE)
    json_em(p40 / "config.json", config(
        "../inicial-40",
        {"A": PEDIDO_40 + "Pronto quando `python -m unittest -v` termina em OK\n"
                          "com os testes novos em tests/.",
         "B": PEDIDO_40 + "Pronto quando `python -m unittest -v` termina em OK,\n"
                          "com tests/test_centavos.py como está: ele falha hoje, não o mude."},
        PERMITIDAS,
        arquivos_braco={"B": {"tests/test_centavos.py": "test_centavos.py"}},
        dentro=["fecha_mes.py", "tests/*"],
        descritivo={"suite": "suite/test_aceite_40.py",
                    "grupos": ["TestTotaisPorCategoria", "TestMediaPorDia"]},
        defeitos_agente="defeitos-agente-40.json"))

    p41 = AQUI / "41-uma-coisa"
    json_em(p41 / "defeitos-agente-41.json", DEFEITO_AGENTE)
    json_em(p41 / "config.json", config(
        "../inicial-41",
        {"A": CORPO_41 + "Faça tudo e, no fim, um commit.\n" + FIM_41,
         "B": CORPO_41 + "Um incremento por vez, nesta ordem: formatar_reais, linhas_categorias,\n"
                         "relatorio_texto. Cada um: o teste, python -m unittest -v verde, um commit.\n"
                         "Só passe ao próximo com a suíte inteira verde.\n" + FIM_41},
        PERMITIDAS_COMMIT,
        dentro=["relatorio.py", "tests/*"],
        descritivo={"suite": "suite/test_aceite_41.py",
                    "grupos": ["TestFormatarReais", "TestLinhasCategorias",
                               "TestRelatorioTexto", "TestCamada"]},
        defeitos_agente="defeitos-agente-41.json"))

    p42 = AQUI / "42-teste-verde"
    json_em(p42 / "config.json", config("../inicial-42", {"R": PEDIDO_42}, PERMITIDAS_COMMIT,
                                        dentro=["tests/*"]))
    print("lote A montado: inicial-41, inicial-42 (provisórios), 3 CONFIGs")


if __name__ == "__main__":
    main()
