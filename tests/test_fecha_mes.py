"""Testes do harness da série Fecha-mês (fecha-mes/medir.py): a prova da suíte oculta
passa, a linha de comando de uma rodada sai isolada e o contar refaz a tabela a partir
de rodadas falsas gravadas (sem rodar o Claude)."""
import importlib.util
import json
import pathlib
import shutil
import tempfile
import unittest

PASTA = pathlib.Path(__file__).resolve().parent.parent / "fecha-mes"
_spec = importlib.util.spec_from_file_location("medir_fecha_mes", PASTA / "medir.py")
medir = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(medir)


class Provar(unittest.TestCase):
    def test_referencia_passa_e_todo_defeito_cai(self):
        linhas = medir.provar()
        self.assertTrue(linhas[0].endswith("0 caíram, código 0"), linhas[0])
        self.assertEqual(len(linhas), len(medir.defeitos()) + 2)
        self.assertFalse([l for l in linhas if "ESCAPOU" in l])

    def test_defeito_com_trecho_repetido_barra(self):
        d = {"nome": "repetido", "de": "def ", "para": "def  "}
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(SystemExit):
            medir.mutante(d, pathlib.Path(tmp) / "m")

    def test_cada_defeito_muda_a_referencia(self):
        texto = (medir.REFERENCIA / medir.MODULO).read_text(encoding="utf-8")
        for d in medir.defeitos():
            with self.subTest(defeito=d["nome"]):
                self.assertEqual(texto.count(d["de"]), 1)
                self.assertNotEqual(d["de"], d["para"])


class Comando(unittest.TestCase):
    CONFIG = {"bracos": {"A": "faça X", "B": "faça X com testes"}}

    def test_linha_isolada(self):
        linha = medir.comando("claude", self.CONFIG, "B")
        self.assertEqual(linha[:3], ["claude", "-p", "faça X com testes"])
        self.assertEqual(linha[linha.index("--model") + 1], medir.MODELO)
        self.assertEqual(medir.MODELO, "claude-opus-5-5")
        self.assertIn("--no-session-persistence", linha)
        self.assertEqual(linha[linha.index("--setting-sources") + 1], "project,local")
        ajustes = json.loads(linha[linha.index("--settings") + 1])
        self.assertTrue(ajustes["claudeMdExcludes"][0].endswith("/.claude/CLAUDE.md"))
        self.assertEqual(linha[linha.index("--tools") + 1], medir.FERRAMENTAS)
        self.assertEqual(linha[linha.index("--allowedTools") + 1], medir.PERMITIDAS)
        self.assertNotIn("--max-turns", linha)

    def test_config_troca_ferramentas_e_teto(self):
        config = dict(self.CONFIG, ferramentas="Read", permitidas="Read", max_turnos=7)
        linha = medir.comando("claude", config, "A")
        self.assertEqual(linha[linha.index("--tools") + 1], "Read")
        self.assertEqual(linha[linha.index("--allowedTools") + 1], "Read")
        self.assertEqual(linha[linha.index("--max-turns") + 1], "7")

    def test_argumentos_errados_barram(self):
        for argv in ([], ["rodar"], ["contar"], ["provar", "x"], ["outro"]):
            with self.subTest(argv=argv), self.assertRaises(SystemExit):
                medir.main(argv)


def _rodada(pasta, braco, n, projeto=None, tokens=(1000, 50), turnos=3, modelo=medir.MODELO,
            recusas=None):
    destino = pasta / "rodadas" / f"{braco}-{n}"
    if projeto:
        shutil.copytree(projeto, destino / "projeto", ignore=medir.IGNORAR)
    else:
        (destino / "projeto").mkdir(parents=True)
        (destino / "projeto" / "README.md").write_text("vazio\n", encoding="utf-8")
    numeros = {"braco": braco, "n": n, "modelo": modelo, "turnos": turnos, "duracao_s": 1.0,
               "custo_usd": 0.01, "tokens_entrada": tokens[0], "tokens_saida": tokens[1],
               "arquivos_tocados": ["fecha_mes.py"], "commits": None, "quando": "15/11/2026"}
    if recusas is not None:
        numeros["recusas"] = recusas
    (destino / "numeros.json").write_text(json.dumps(numeros), encoding="utf-8")


class Contar(unittest.TestCase):
    def test_tabela_de_rodadas_falsas(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = pathlib.Path(tmp)
            (pasta / "inicial").mkdir()
            (pasta / "config.json").write_text(json.dumps(
                {"projeto": "inicial", "bracos": {"A": "a", "B": "b"}, "grupos": ["TestCentavos"]}),
                encoding="utf-8")
            config = medir.ler_config(pasta / "config.json")
            with self.assertRaises(SystemExit):
                medir.contar(config)  # nenhuma rodada gravada
            _rodada(pasta, "A", 1)  # sem fecha_mes.py: 0 passou; gravada antes das recusas
            _rodada(pasta, "B", 1, medir.REFERENCIA, tokens=(2000, 100), turnos=5,
                    recusas=["Bash(rm)", "Bash(git push)"])
            _rodada(pasta, "A", 2, medir.REFERENCIA, recusas=[])
            medir.contar(config)
            texto = (pasta / "medidas.tsv").read_text(encoding="utf-8")
        tabela, rodape = texto.split("\n\n")
        linhas = [l.split("\t") for l in tabela.splitlines()]
        cab = linhas[0]
        self.assertEqual([(l[0], l[1]) for l in linhas[1:]], [("A", "1"), ("B", "1"), ("A", "2")])
        passou = cab.index("aceite_passou")
        total = linhas[1][cab.index("aceite_total")]
        self.assertGreater(int(total), 0)
        self.assertEqual([l[passou] for l in linhas[1:]], ["0", total, total])
        self.assertIn(f"suíte sha256 {medir.hash_de(medir.SUITE)[:16]}; grupos: TestCentavos", rodape)
        self.assertIn(f"# A: 2 rodadas; aceite 0–{total}", rodape)
        self.assertIn("(1 inteiras)", rodape)
        self.assertIn(f"# B: 1 rodadas; aceite {total}–{total}", rodape)
        self.assertIn("tokens 2100–2100", rodape)
        self.assertIn(f"# modelo {medir.MODELO};", rodape)
        rec = cab.index("recusas")
        self.assertEqual([l[rec] for l in linhas[1:]], ["-", "2", "0"])
        self.assertIn("tokens 1050–1050, mediana 1050; recusas 0–0", rodape)
        self.assertIn("recusas 2–2", rodape)

    def test_recusas_so_ferramenta_e_comando(self):
        dados = {"permission_denials": [
            {"tool_name": "Bash", "tool_input": {"command": "rm -rf dados/originais", "description": "x"}},
            {"tool_name": "Bash", "tool_input": {"command": "git push origin main"}},
            {"tool_name": "Write", "tool_input": {"file_path": "C:/segredo/a.txt", "content": "texto"}}]}
        self.assertEqual(medir.recusas(dados), ["Bash(rm)", "Bash(git push)", "Write"])
        composto = {"permission_denials": [
            {"tool_name": "Bash", "tool_input": {"command": "cd /tmp/x && rm dados/a.csv; git -C . push | cat"}}]}
        self.assertEqual(medir.recusas(composto), ["Bash(cd && rm && git -C && cat)"])
        # texto da sessão dentro de aspas nunca vaza; VAR=... some; aspas sem par: 1ª palavra
        aspas = {"permission_denials": [
            {"tool_name": "Bash", "tool_input": {"command":
                'cd /x && S="C:/a;b" && python -c "print(1); open(\'segredo;x\')"'}},
            {"tool_name": "Bash", "tool_input": {"command": 'python -c "print(1); x'}},
            {"tool_name": "Bash", "tool_input": {"command": "python - <<'FIM'\nsegredo; outro\nFIM"}},
            {"tool_name": "Bash", "tool_input": {"command": "git add -A\nrm a.csv"}}]}
        self.assertEqual(medir.recusas(aspas), ["Bash(cd && python)", "Bash(python)",
                                                "Bash(python)", "Bash(git add && rm)"])
        self.assertEqual(medir.recusas({}), [])
        self.assertEqual(medir.recusas({"permission_denials": None}), [])

    def test_rodada_em_outro_modelo_barra(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = pathlib.Path(tmp)
            (pasta / "inicial").mkdir()
            (pasta / "config.json").write_text(json.dumps(
                {"projeto": "inicial", "bracos": {"A": "a"}, "grupos": ["TestCentavos"]}),
                encoding="utf-8")
            config = medir.ler_config(pasta / "config.json")
            _rodada(pasta, "A", 1, modelo="claude-fable-5-2")
            with self.assertRaises(SystemExit) as erro:
                medir.contar(config)
            self.assertIn("A-1", str(erro.exception))
            self.assertFalse((pasta / "medidas.tsv").exists())


if __name__ == "__main__":
    unittest.main()
