"""Provas do fecha-mes/preencher_med.py (PKD, 24/12/2026).

Prova 1: marcador plantado sem valor -> erro e nada gravado.
Prova 2: aplicado ao 39 (medidas.tsv + marcadores.tsv), reproduz os números
que saíram na fala e na legenda do post 39.
"""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FM = RAIZ / "fecha-mes"
sys.path.insert(0, str(FM))
import preencher_med as pm  # noqa: E402

TSV39 = FM / "39-plan-mode" / "medidas.tsv"
MAP39 = FM / "39-plan-mode" / "marcadores.tsv"
POST39 = RAIZ.parent / "post-39-plan-mode"

# Linhas publicadas do 39 (narracao.txt l.2 e l.4; legenda.md l.33 e l.34), com o
# número trocado pelo marcador da EST.
FALA39 = {
    "1 | Plan mode, <MED39: rodadas> vezes: nenhum arquivo do projeto mudou. Eu sou o Chipo.":
        "1 | Plan mode, cinco vezes: nenhum arquivo do projeto mudou. Eu sou o Chipo.",
    "6 | Pedimos só o plano, <MED39: rodadas> vezes, e conferimos o repositório e as camadas. "
    "Com as camadas escritas no arquivo de instruções, <MED39: proposto camadas fala> planos "
    "entregava ao relatório o total pronto. O próprio relatório chamava a soma.":
        "6 | Pedimos só o plano, cinco vezes, e conferimos o repositório e as camadas. "
        "Com as camadas escritas no arquivo de instruções, nenhum dos cinco planos "
        "entregava ao relatório o total pronto. O próprio relatório chamava a soma.",
}
TELA39 = {
    "O que medi: <MED39: arquivos> arquivos do projeto editados em <MED39: rodadas> rodadas "
    "que pediam só o plano; <MED39: proposto camadas> planos entregavam ao relatório o total "
    "já somado, com a seção Camadas do CLAUDE.md na pasta.":
        "O que medi: 0 arquivos do projeto editados em 5 rodadas que pediam só o plano; "
        "0 de 5 planos entregavam ao relatório o total já somado, com a seção Camadas do "
        "CLAUDE.md na pasta.",
    "Feito com IA · revisado por um dev · v<MED39: cli> · <MED39: data>":
        "Feito com IA · revisado por um dev · v2.1.337 · 23/12/2026",
    # "Resultado do MED39" da EST (serie-08/roteiro.md)
    "arquivos <MED39: arquivos rodadas>; controle <MED39: controle>; turnos <MED39: turnos>; "
    "<MED39: duracao> s; US$ <MED39: custo>":
        "arquivos 0 de 5; controle 0; turnos 4; 46,0 a 57,6 s; US$ 0,2242 a 0,2427",
}


def rodar(*args):
    err, out = io.StringIO(), io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(out):
        cod = pm.main(list(args))
    return cod, out.getvalue(), err.getvalue()


class TestPreencherMed(unittest.TestCase):
    def setUp(self):
        cab, dados = pm.ler_tsv(TSV39)
        self.conta = pm.Conta(cab, dados, "medidas.tsv")
        self.mapa = pm.ler_marcadores(MAP39)
        self.tmp = Path(tempfile.mkdtemp())

    # Prova 1
    def test_marcador_plantado_sem_valor_falha_e_nao_grava(self):
        alvo = self.tmp / "narracao.txt"
        alvo.write_text("1 | Plan mode, <MED39: rodadas> vezes; <MED39: plantado sem valor>.\n",
                        encoding="utf-8")
        cod, out, err = rodar("--med", "39", "--tsv", str(TSV39), "--marcadores", str(MAP39),
                              str(alvo))
        self.assertEqual(cod, 2)
        self.assertIn("<MED39: plantado sem valor>", err)
        self.assertFalse((self.tmp / "narracao.med.txt").exists())

    def test_marcador_de_outro_med_falha(self):
        with self.assertRaises(pm.Erro):
            pm.preencher("<MED40: rodadas>", self.mapa, self.conta, False, med=39)

    # Prova 2
    def test_39_reproduz_fala_publicada(self):
        for modelo, publicado in FALA39.items():
            novo, _ = pm.preencher(modelo, self.mapa, self.conta, fala=True, med=39)
            self.assertEqual(novo, publicado)

    def test_39_reproduz_tela_publicada(self):
        for modelo, publicado in TELA39.items():
            novo, _ = pm.preencher(modelo, self.mapa, self.conta, fala=False, med=39)
            self.assertEqual(novo, publicado)

    def test_39_publicado_bate_com_os_arquivos_do_post(self):
        if not POST39.exists():
            self.skipTest("post-39-plan-mode fora desta árvore")
        narr = (POST39 / "narracao.txt").read_text(encoding="utf-8")
        leg = (POST39 / "legenda.md").read_text(encoding="utf-8")
        for publicado in FALA39.values():
            self.assertIn(publicado, narr)
        for publicado in list(TELA39.values())[:2]:
            self.assertIn(publicado, leg)

    def test_cli_grava_med_e_imprime_origem(self):
        alvo = self.tmp / "narracao.txt"
        alvo.write_bytes((list(FALA39)[0] + "\r\n").encode("utf-8"))  # CRLF preservado
        cod, out, _ = rodar("--med", "39", "--tsv", str(TSV39), "--marcadores", str(MAP39),
                            str(alvo))
        self.assertEqual(cod, 0)
        self.assertIn("rodadas\tcinco\tmedidas.tsv l.3-7", out)
        self.assertEqual((self.tmp / "narracao.med.txt").read_bytes(),
                         (list(FALA39.values())[0] + "\r\n").encode("utf-8"))
        self.assertIn("<MED39", alvo.read_text(encoding="utf-8"))  # original intacto

    # O erro do 39 ("4 de 5" na fala com a medida 5 de 5) e os tokens
    def test_fracao_na_fala_por_extenso(self):
        v, *_ = self.conta.avaliar("fracao(parou_no_teto=não; braco=P)")
        self.assertEqual(pm.formatar(v, True, {}), "cinco de cinco")
        self.assertEqual(pm.formatar(v, False, {}), "5 de 5")

    def test_tokens_entrada_nao_o_resumo(self):
        v, *_ = self.conta.avaliar("mediana(tokens_entrada; braco=P)")
        self.assertEqual(v, 64162)  # o resumo "#" diz 69186 (entrada + saída)
        with self.assertRaisesRegex(pm.Erro, "tokens_entrada"):
            self.conta.avaliar("mediana(tokens; braco=P)")

    def test_celula_vazia_falha(self):
        with self.assertRaisesRegex(pm.Erro, "célula vazia"):
            self.conta.avaliar("unico(testes_agente; braco=P)")

    def test_extenso(self):
        casos = {0: "zero", 1: "um", 12: "doze", 21: "vinte e um", 100: "cem",
                 101: "cento e um", 245: "duzentos e quarenta e cinco", 1000: "mil",
                 1200: "mil e duzentos", 64162: "sessenta e quatro mil cento e sessenta e dois"}
        for n, t in casos.items():
            self.assertEqual(pm.extenso(n), t)
        self.assertEqual(pm.extenso(2, fem=True), "duas")
        self.assertEqual(pm.extenso(200, fem=True), "duzentas")


if __name__ == "__main__":
    unittest.main()
