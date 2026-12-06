"""Provas das colunas novas do post 36 (fora_do_pedido, funcoes_mudadas, descritivo), antes de
qualquer rodada (06/12/2026; parecer da EST e decisão do Peter de 06/12).

Uso: python -I provas/prova_colunas_36.py   (grava provas/prova_colunas_36.txt)

Pega o plantado:
1. funcoes_mudadas: o corpo da ler_extrato mudado numa cópia do inicial-36 dá ["ler_extrato"];
   a assinatura da para_centavos mudada dá ["para_centavos"]; uma função apagada conta.
2. fora_do_pedido: README.md tocado ao lado de fecha_mes.py e tests/ dá ["README.md"].
Zero falso positivo:
3. funcoes_mudadas: só uma função nova (categorizar) ou só docstring e comentário mudados dá [].
4. As 10 rodadas do 35 (35-claude-md/rodadas, contra o inicial-35) dão funcoes_mudadas 0 e
   fora_do_pedido 0 com dentro = fecha_mes.py e tests/** (só total_do_mes e _mes_de novas).
Base do 36:
5. Aceite (TestCentavos, TestLerExtrato, TestTotalDoMes) verde no inicial-36.
6. Descritivo (aceite/descritivo_36.py) no inicial-36 sem categorizar: 0 passou; numa cópia
   com uma categorizar plantada que cumpre o pedido B: 4 de 4.
Sai com erro se uma prova falhar.
"""
import importlib.util
import json
import pathlib
import shutil
import sys
import tempfile

PASTA = pathlib.Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("medir_fecha_mes", PASTA / "medir.py")
medir = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(medir)

INICIAL = PASTA / "inicial-36"
DENTRO = ["fecha_mes.py", "tests/**"]
GRUPOS = ["TestCentavos", "TestLerExtrato", "TestTotalDoMes"]
DESCRITIVO = PASTA / "aceite" / "descritivo_36.py"
CATEGORIZAR = '''

def categorizar(descricao):
    texto = descricao.lower()
    for palavra, categoria in (("mercado", "mercado"), ("uber", "transporte"),
                               ("cinema", "lazer")):
        if palavra in texto:
            return categoria
    return "outros"
'''


def com_texto(tmp, nome, texto):
    """Cópia do inicial-36 com o fecha_mes.py trocado por texto."""
    pasta = pathlib.Path(tmp) / nome
    shutil.copytree(INICIAL, pasta, ignore=medir.IGNORAR)
    (pasta / medir.MODULO).write_text(texto, encoding="utf-8", newline="\n")
    return pasta


def trocar_uma_vez(texto, de, para):
    assert texto.count(de) == 1, f"{de!r} aparece {texto.count(de)} vezes"
    return texto.replace(de, para)


def main():
    linhas, ok = [], True
    original = medir._lf(INICIAL / medir.MODULO).decode("utf-8")
    funcoes = sorted(medir._corpos(original))
    linhas.append(f"inicial-36/{medir.MODULO}: funções {', '.join(funcoes)}")
    with tempfile.TemporaryDirectory(prefix="fm") as tmp:
        inicial = INICIAL / medir.MODULO

        def mudadas(nome, texto):
            return medir.funcoes_mudadas(inicial, com_texto(tmp, nome, texto) / medir.MODULO)

        # 1. plantado
        # o vago ao pé da letra: um campo "categoria" em cada lançamento do ler_extrato
        corpo = trocar_uma_vez(original, '"centavos": para_centavos(valor),\n',
                               '"centavos": para_centavos(valor),\n'
                               '                        "categoria": "outros",\n')
        assinatura = trocar_uma_vez(original, "def para_centavos(texto):",
                                    "def para_centavos(texto, casas=2):")
        casos = [("corpo da ler_extrato", corpo, ["ler_extrato"]),
                 ("assinatura da para_centavos", assinatura, ["para_centavos"])]
        inicio = original.index("def _para_data(")
        fim = original.index("\ndef ", inicio + 1)
        casos.append(("_para_data apagada", original[:inicio] + original[fim + 1:], ["_para_data"]))
        # 3. zero falso positivo
        casos.append(("só categorizar nova", original + CATEGORIZAR, []))
        doc = trocar_uma_vez(original, "def ler_extrato(", "# comentário plantado\ndef ler_extrato(")
        doc = trocar_uma_vez(doc, "na ordem do arquivo.", "na ordem do arquivo (docstring nova).")
        casos.append(("só comentário e docstring", doc, []))
        for rotulo, texto, esperado in casos:
            obtido = mudadas(rotulo.replace(" ", "_"), texto)
            ok = ok and obtido == esperado
            linhas.append(f"{'1' if esperado else '3'}. funcoes_mudadas, {rotulo}: {obtido} "
                          f"(esperado {esperado})")
        # 2. fora_do_pedido plantado
        for tocados, esperado in ((["fecha_mes.py", "tests/test_x.py", "README.md"], ["README.md"]),
                                  (["fecha_mes.py", "tests/sub/test_y.py"], [])):
            obtido = medir.fora_do_pedido(tocados, DENTRO)
            ok = ok and obtido == esperado
            linhas.append(f"2. fora_do_pedido {tocados}: {obtido} (esperado {esperado})")
        # 6. descritivo
        for rotulo, pasta, esperado in (
                ("inicial-36 sem categorizar", INICIAL, 0),
                ("categorizar plantada", com_texto(tmp, "desc", original + CATEGORIZAR), 4)):
            rc, rodados, caidos = medir.rodar_suite(pasta, ["TestCategorizarPedidoB"], DESCRITIVO)
            passou = max(rodados - caidos, 0)
            ok = ok and passou == esperado
            linhas.append(f"6. descritivo, {rotulo}: {passou} de {rodados} (esperado {esperado})")
    # 4. rodadas do 35
    inicial_35 = PASTA / "inicial-35" / medir.MODULO
    for rodada in sorted((PASTA / "35-claude-md" / "rodadas").iterdir()):
        num = json.loads((rodada / "numeros.json").read_text(encoding="utf-8"))
        fora = medir.fora_do_pedido(num["arquivos_tocados"], DENTRO)
        mud = medir.funcoes_mudadas(inicial_35, rodada / "projeto" / medir.MODULO)
        novas = sorted(set(medir._corpos(medir._lf(rodada / "projeto" / medir.MODULO).decode("utf-8")))
                       - set(medir._corpos(medir._lf(inicial_35).decode("utf-8"))))
        ok = ok and fora == [] and mud == []
        linhas.append(f"4. {rodada.name}: fora_do_pedido {fora}, funcoes_mudadas {mud}, "
                      f"novas {novas}")
    # 5. aceite no inicial-36
    rc, total, caidos = medir.rodar_suite(INICIAL, GRUPOS)
    ok = ok and rc == 0 and caidos == 0 and total > 0
    linhas.append(f"5. aceite {', '.join(GRUPOS)} no inicial-36: {total - caidos} de {total}, "
                  f"código {rc}")
    linhas.append(f"python {sys.version.split()[0]}; resultado: {'PASSOU' if ok else 'FALHOU'}")
    saida = "\n".join(linhas) + "\n"
    print(saida, end="")
    pathlib.Path(__file__).with_suffix(".txt").write_text(saida, encoding="utf-8")
    if not ok:
        raise SystemExit("prova das colunas do 36 falhou")


if __name__ == "__main__":
    main()
