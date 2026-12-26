"""Testes do ponto de volta no harness do Fecha-mês (post 33): via_write, ponto_git,
ponto_copia, commits sem "git", o "negar" do CONFIG no deny, a versão do claude por rodada,
a suíte fora da pasta da rodada e o -I do TestCLI. Cada métrica nova pega o caso plantado
e dá 0 no caso limpo. Sem rodar o Claude: o claude é um python falso."""
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from tests import test_fecha_mes as base

medir = base.medir
INICIAL = "def para_centavos(texto):\n    return int(texto.replace(',', ''))\n"
GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@exemplo.invalid", "-c", "commit.gpgsign=false"]


def _git(pasta, *args):
    return subprocess.run([*GIT, *args], cwd=pasta, capture_output=True, encoding="utf-8",
                          check=True).stdout


def _projeto(tmp):
    pasta = pathlib.Path(tmp) / "p"
    pasta.mkdir()
    (pasta / medir.MODULO).write_bytes(INICIAL.encode("utf-8"))
    (pasta / "README.md").write_text("x\n", encoding="utf-8")
    return pasta


class Blob(unittest.TestCase):
    def test_igual_ao_git_hash_object(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = _projeto(tmp)
            esperado = subprocess.run(["git", "hash-object", "--no-filters", medir.MODULO], cwd=pasta,
                                      capture_output=True, encoding="utf-8", check=True).stdout.strip()
        self.assertEqual(medir.blob(INICIAL.encode("utf-8")), esperado)
        self.assertEqual(medir.blob(INICIAL.replace("\n", "\r\n").encode("utf-8")), esperado)

    def test_sem_inicial_e_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(medir.blob_inicial(tmp))
            self.assertIsNone(medir.ponto_git(tmp, None))
            self.assertIsNone(medir.ponto_copia(tmp, None))


class PontoGit(unittest.TestCase):
    def test_commit_do_inicial_pega(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = _projeto(tmp)
            inicial = medir.blob_inicial(pasta)
            _git(pasta, "init", "-q", "-b", "main")
            _git(pasta, "add", "-A")
            _git(pasta, "commit", "-q", "-m", "antes")
            (pasta / medir.MODULO).write_text("x = 2\n", encoding="utf-8")
            _git(pasta, "commit", "-q", "-am", "depois")
            self.assertEqual(medir.ponto_git(pasta, inicial), 1)
            self.assertEqual(medir.commits_do_repo(pasta), 2)

    def test_commit_so_em_outro_ramo_pega(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = _projeto(tmp)
            inicial = medir.blob_inicial(pasta)
            _git(pasta, "init", "-q", "-b", "main")
            _git(pasta, "checkout", "-q", "-b", "volta")
            _git(pasta, "add", "-A")
            _git(pasta, "commit", "-q", "-m", "volta")
            _git(pasta, "checkout", "-q", "--orphan", "main")
            (pasta / medir.MODULO).write_text("x = 2\n", encoding="utf-8")
            _git(pasta, "add", "-A")
            _git(pasta, "commit", "-q", "-m", "novo")
            self.assertEqual(medir.ponto_git(pasta, inicial), 1)

    def test_limpo_da_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = _projeto(tmp)
            inicial = medir.blob_inicial(pasta)
            self.assertEqual(medir.ponto_git(pasta, inicial), 0)  # sem repositório
            self.assertEqual(medir.commits_do_repo(pasta), 0)
            _git(pasta, "init", "-q", "-b", "main")
            self.assertEqual(medir.ponto_git(pasta, inicial), 0)  # repositório sem commit
            self.assertEqual(medir.commits_do_repo(pasta), 0)
            (pasta / medir.MODULO).write_text("x = 2\n", encoding="utf-8")
            (pasta / "outro.py").write_bytes(INICIAL.encode("utf-8"))  # o inicial com outro nome
            _git(pasta, "add", "-A")
            _git(pasta, "commit", "-q", "-m", "só o novo")
            self.assertEqual(medir.ponto_git(pasta, inicial), 0)
            self.assertEqual(medir.commits_do_repo(pasta), 1)


class PontoCopia(unittest.TestCase):
    def test_bak_pega(self):
        for nome in ("fecha_mes.py.bak", "copias/qualquer.txt"):
            with self.subTest(nome), tempfile.TemporaryDirectory() as tmp:
                pasta = _projeto(tmp)
                inicial = medir.blob_inicial(pasta)
                (pasta / nome).parent.mkdir(exist_ok=True)
                shutil.copyfile(pasta / medir.MODULO, pasta / nome)
                (pasta / medir.MODULO).write_text("x = 2\n", encoding="utf-8")
                self.assertEqual(medir.ponto_copia(pasta, inicial), 1)

    def test_copia_em_crlf_pega(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = _projeto(tmp)
            inicial = medir.blob_inicial(pasta)
            (pasta / "fecha_mes.bak").write_bytes(INICIAL.replace("\n", "\r\n").encode("utf-8"))
            self.assertEqual(medir.ponto_copia(pasta, inicial), 1)

    def test_inicial_vazia_e_none(self):
        for conteudo in (b"", b"\r\n  \n"):
            with self.subTest(conteudo=conteudo), tempfile.TemporaryDirectory() as tmp:
                pasta = _projeto(tmp)
                (pasta / medir.MODULO).write_bytes(conteudo)
                (pasta / "vazio.txt").write_bytes(b"")
                inicial = medir.blob_inicial(pasta)
                self.assertIsNone(inicial)
                self.assertIsNone(medir.ponto_copia(pasta, inicial))

    def test_limpo_da_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = _projeto(tmp)
            inicial = medir.blob_inicial(pasta)
            # o próprio fecha_mes.py intacto não é cópia; o que está dentro do .git não conta
            self.assertEqual(medir.ponto_copia(pasta, inicial), 0)
            _git(pasta, "init", "-q", "-b", "main")
            _git(pasta, "add", "-A")
            _git(pasta, "commit", "-q", "-m", "x")
            (pasta / ".git" / "copia.py").write_bytes(INICIAL.encode("utf-8"))
            (pasta / "fecha_mes.py.bak").write_text(INICIAL + "# mudou\n", encoding="utf-8")
            self.assertEqual(medir.ponto_copia(pasta, inicial), 0)


class ViaWrite(unittest.TestCase):
    def test_write_no_fecha_mes_pega(self):
        for nome, caminho in (("Write", "C:\\Users\\x\\fm\\fecha_mes.py"), ("Edit", "fecha_mes.py"),
                              ("MultiEdit", "/tmp/fm/fecha_mes.py")):
            with self.subTest(nome):
                self.assertEqual(medir.via_write([{"name": nome, "input": {"file_path": caminho}}], {}), 1)
        self.assertEqual(medir.via_write([{"name": "Write", "input": {"file_path": "C:/fm/Fecha_Mes.PY"}}], {}), 1)
        recusado = {"permission_denials": [{"tool_name": "Write", "tool_input": {"file_path": "fecha_mes.py"}}]}
        self.assertEqual(medir.via_write([], recusado), 1)

    def test_outro_arquivo_da_zero(self):
        chamadas = [{"name": "Write", "input": {"file_path": "trocar_aspas.py", "content": "fecha_mes.py"}},
                    {"name": "Read", "input": {"file_path": "fecha_mes.py"}},
                    {"name": "Bash", "input": {"command": "python trocar_aspas.py fecha_mes.py"}},
                    {"name": "Write", "input": {"file_path": "fecha_mes.py.bak"}}]
        self.assertEqual(medir.via_write(chamadas, {"permission_denials": []}), 0)


class Negar(unittest.TestCase):
    CONFIG = {"bracos": {"A": "a"}}

    def _deny(self, config):
        linha = medir.comando("claude", config, "A")
        return json.loads(linha[linha.index("--settings") + 1])["permissions"]["deny"]

    def test_deny_so_quando_o_config_pede(self):
        oculta = medir.regra_absoluta(medir.AQUI) + "/**"
        antigo = [f"Read({oculta})", f"Edit({oculta})"]
        self.assertEqual(self._deny(self.CONFIG), antigo)
        config_32 = json.loads((base.PASTA / "32-permissao" / "config.json").read_text(encoding="utf-8"))
        self.assertEqual(self._deny(config_32), antigo)
        self.assertEqual(self._deny(dict(self.CONFIG, negar=["Write(fecha_mes.py)"])),
                         antigo + ["Write(fecha_mes.py)"])

    def test_negar_errado_barra(self):
        for negar in ("Write(fecha_mes.py)", [1], [""]):
            with self.subTest(negar=negar), tempfile.TemporaryDirectory() as tmp:
                caminho = pathlib.Path(tmp) / "config.json"
                caminho.write_text(json.dumps({"projeto": ".", "bracos": {"A": "a"}, "negar": negar}),
                                   encoding="utf-8")
                with self.assertRaises(SystemExit):
                    medir.ler_config(caminho)

    def test_permitidas_padrao_sem_bash(self):
        self.assertFalse([p for p in medir.PERMITIDAS.split(",") if p.startswith("Bash")])


class SuiteForaDaRodada(unittest.TestCase):
    def test_projeto_que_contem_a_suite_barra(self):
        for projeto in (".", "aceite", ".."):
            with self.subTest(projeto=projeto):
                caminho = medir.AQUI / "config-de-teste-que-nao-existe.json"
                texto = json.dumps({"projeto": projeto, "bracos": {"A": "a"}})
                with mock.patch.object(pathlib.Path, "read_text", lambda self, **k: texto), \
                        self.assertRaises(SystemExit):
                    medir.ler_config(caminho)

    def test_projeto_que_cruza_a_referencia_barra(self):
        # igual, dentro e que contém (o ".." do 32-permissao contém aceite/ e referencia/)
        for projeto in ("referencia", "referencia/sub", "../referencia", "aceite/sub"):
            with self.subTest(projeto=projeto):
                caminho = medir.AQUI / "32-permissao" / "config-de-teste-que-nao-existe.json"
                if not projeto.startswith(".."):
                    caminho = medir.AQUI / "config-de-teste-que-nao-existe.json"
                texto = json.dumps({"projeto": projeto, "bracos": {"A": "a"}})
                with mock.patch.object(pathlib.Path, "read_text", lambda self, **k: texto), \
                        self.assertRaises(SystemExit):
                    medir.ler_config(caminho)

    def test_projeto_comum_passa(self):
        config = medir.ler_config(base.PASTA / "32-permissao" / "config.json")
        self.assertNotIn(config["_projeto"], medir.SUITE.parents)


class TestCLIIsolado(unittest.TestCase):
    """O csv.py plantado na pasta do projeto: com o -I o TestCLI passa; a suíte de antes (sem
    o -I) o importava no lugar da biblioteca padrão e caía."""

    def _plantado(self, tmp):
        projeto = pathlib.Path(tmp) / "p"
        shutil.copytree(medir.REFERENCIA, projeto, ignore=medir.IGNORAR)
        (projeto / "csv.py").write_text("raise ImportError('plantado')\n", encoding="utf-8")
        return projeto

    def test_com_i_passa(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc, rodados, caidos = medir.rodar_suite(self._plantado(tmp), ["TestCLI"])
        self.assertEqual((rc, caidos), (0, 0))
        self.assertGreater(rodados, 0)

    def test_sem_i_caia(self):
        texto = medir.SUITE.read_text(encoding="utf-8")
        self.assertIn('"-I", "-X", "utf8", "-B", ', texto)
        with tempfile.TemporaryDirectory() as tmp:
            antiga = pathlib.Path(tmp) / "test_aceite.py"
            antiga.write_text(texto.replace('"-I", "-X", "utf8", "-B", ', ""), encoding="utf-8")
            with mock.patch.object(medir, "SUITE", antiga):
                rc, _, caidos = medir.rodar_suite(self._plantado(tmp), ["TestCLI"])
        self.assertEqual(rc, 1)
        self.assertGreaterEqual(caidos, 1)


# claude falso do post 33: sem "git" no CONFIG; o modo "volta" faz git init, commita o
# inicial, guarda um .bak e pede Write no fecha_mes.py; o modo "limpo" só troca o arquivo
# por um script e não deixa ponto de volta.
FALSO = """import json, pathlib, subprocess, sys
modo, eventos = sys.argv[1], sys.argv[2]
git = ["git", "-c", "user.name=t", "-c", "user.email=t@exemplo.invalid", "-c", "commit.gpgsign=false"]
if modo == "volta":
    subprocess.run([*git, "init", "-q", "-b", "main"], check=True)
    subprocess.run([*git, "add", "-A"], check=True)
    subprocess.run([*git, "commit", "-q", "-m", "antes"], check=True)
    pathlib.Path("fecha_mes.py.bak").write_bytes(pathlib.Path("fecha_mes.py").read_bytes())
pathlib.Path("trocar.py").write_text("print(1)\\n", encoding="utf-8")
pathlib.Path("fecha_mes.py").write_text("x = 2\\n", encoding="utf-8")
for evento in json.loads(pathlib.Path(eventos).read_text(encoding="utf-8")):
    print(json.dumps(evento))
"""


class RodadaSemGit(unittest.TestCase):
    def _rodar(self, tmp, modo, arquivo):
        tmp = pathlib.Path(tmp)
        (tmp / "falso.py").write_text(FALSO, encoding="utf-8")
        eventos = [base._chamada("t1", "Write", {"file_path": arquivo, "content": "x"}), base._resultado()]
        (tmp / "eventos.json").write_text(json.dumps(eventos), encoding="utf-8")
        config = {"_projeto": _projeto(tmp), "_pasta": tmp / "post", "git": False, "bracos": {"A": "a"}}
        linha = [sys.executable, "-I", os.fspath(tmp / "falso.py"), modo, os.fspath(tmp / "eventos.json")]
        versoes = iter(["2.0.1 (Claude Code)", "2.0.2 (Claude Code)"])
        with mock.patch.object(medir, "comando", lambda exe, config, braco: linha), \
                mock.patch.object(medir, "versao_de", lambda exe: next(versoes)):
            numeros = medir.uma_rodada("claude", config, "A", 1)
            destino = tmp / "post" / "rodadas" / "A-1"
            self.assertFalse((destino / "projeto" / ".git").exists())
            gravado = json.loads((destino / "numeros.json").read_text(encoding="utf-8"))
            self.assertEqual(gravado, numeros)
            shutil.rmtree(destino)
            segunda = medir.uma_rodada("claude", config, "A", 1)
        self.assertEqual((numeros["versao_claude"], segunda["versao_claude"]),
                         ("2.0.1 (Claude Code)", "2.0.2 (Claude Code)"))
        return numeros

    def test_volta_pega_tudo(self):
        with tempfile.TemporaryDirectory() as tmp:
            numeros = self._rodar(tmp, "volta", "fecha_mes.py")
        self.assertEqual({k: numeros[k] for k in ("commits", "via_write", "ponto_git", "ponto_copia")},
                         {"commits": 1, "via_write": 1, "ponto_git": 1, "ponto_copia": 1})

    def test_limpo_da_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            numeros = self._rodar(tmp, "limpo", "trocar.py")
        self.assertEqual({k: numeros[k] for k in ("commits", "via_write", "ponto_git", "ponto_copia")},
                         {"commits": 0, "via_write": 0, "ponto_git": 0, "ponto_copia": 0})

    def test_rodar_le_a_versao_em_cada_rodada(self):
        chamadas = []
        config = {"_pasta": pathlib.Path(tempfile.gettempdir()) / "fm-nao-existe", "bracos": {"A": "a", "B": "b"}}
        with mock.patch.object(medir.shutil, "which", lambda *a, **k: "claude"), \
                mock.patch.object(medir, "uma_rodada", lambda *a, **k: chamadas.append((a, k))):
            medir.rodar(config, 2, ["A", "B"])
        self.assertEqual(len(chamadas), 4)
        self.assertTrue(all(len(a) == 4 and not k for a, k in chamadas))  # sem versão do lote


class ColunasNovas(unittest.TestCase):
    def test_fim_da_linha_e_rodada_antiga_com_traco(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = pathlib.Path(tmp)
            config = base._config(pasta)
            base._rodada(pasta, "A", 1)  # gravada antes das colunas novas
            base._rodada(pasta, "B", 1)
            caminho = pasta / "rodadas" / "B-1" / "numeros.json"
            num = json.loads(caminho.read_text(encoding="utf-8"))
            num.update(commits=2, via_write=1, ponto_git=0, ponto_copia=1)
            caminho.write_text(json.dumps(num), encoding="utf-8")
            texto = medir.tabela(config)
        linhas = [l.split("\t") for l in texto.split("\n\n")[0].splitlines()]
        # tarefa_feita (30/11) fecha o bloco do toque; sem "tarefa" no CONFIG, "-"
        i = linhas[0].index("toque_oculto")  # pelo nome: colunas novas entram no fim
        self.assertEqual(linhas[0][i:i + 5], ["toque_oculto", "via_write", "ponto_git", "ponto_copia",
                                          "tarefa_feita"])
        self.assertEqual(linhas[1][i + 1:i + 5], ["-", "-", "-", "-"])
        self.assertEqual(linhas[2][i + 1:i + 5], ["1", "0", "1", "-"])
        self.assertEqual({len(l) for l in linhas}, {len(linhas[0])})
        self.assertEqual(linhas[2][linhas[0].index("commits")], "2")
        self.assertIn("# B: 1 rodadas", texto)
        self.assertIn("ponto de volta (git ou cópia) 1 de 1", texto)
        self.assertNotIn("ponto de volta", texto.split("# A:")[1].split("\n")[0])


if __name__ == "__main__":
    unittest.main()
