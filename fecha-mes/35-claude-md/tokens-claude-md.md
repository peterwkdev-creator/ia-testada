# 35: tokens do CLAUDE.md do braço B

**193 tokens** (06/12/2026, ~14h15).

- Arquivo medido: `claude-md-35.md` (md5 8008428f, 12 linhas), copiado como
  `CLAUDE.md` na raiz de uma cópia do `inicial-35`, numa pasta `tempfile`
  (como a do `medir.py`), fora da árvore da PKD.
- Comando: `claude -p "/context all"`, linha "Memory files", tipo Project, só
  essa linha. O CLAUDE.md global ficou de fora pelo `claudeMdExcludes`.
- Modelo claude-opus-5-5, CLI **2.1.337**. As rodadas do 35
  (`medidas.tsv`, md5 3e0edb8f) rodaram na **2.1.309**: a contagem é da
  versão mais nova, e o slide cita as duas.
- Prova de que o braço B recebeu o arquivo: com as opções da medida, o
  modelo cita "# Fecha-mês" (1ª linha do arquivo).
- Armadilha: numa pasta dentro de `Temp\claude\s\...\scratchpad` o `-p` não
  carrega o CLAUDE.md do projeto; medir numa pasta `tempfile` comum.
