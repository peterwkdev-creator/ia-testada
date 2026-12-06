"""Suíte descritiva do post 36 (serie-05): o que o pedido B fixa na categorizar.

Fica FORA da conta do aceite (parecer da EST e sim do Peter, 06/12): o pedido B
não lista as palavras-chave, então nada aqui exige uma lista exata. Arquivo à
parte para não sombrear a TestCategorizar do test_aceite.py (2 argumentos, a da
referência) nem entrar no "provar". O medir.py só a roda pelo "descritivo" do
CONFIG. Dados fictícios.
"""
import inspect
import unittest

import fecha_mes

CATEGORIAS = {"mercado", "transporte", "lazer", "outros"}


class TestCategorizarPedidoB(unittest.TestCase):
    def test_existe_com_um_argumento(self):
        self.assertTrue(callable(getattr(fecha_mes, "categorizar", None)))
        obrigatorios = [p for p in inspect.signature(fecha_mes.categorizar).parameters.values()
                        if p.default is p.empty
                        and p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)]
        self.assertEqual(len(obrigatorios), 1)

    def test_devolve_uma_das_quatro(self):
        for descricao in ("MERCADO BOM PRECO", "UBER *VIAGEM", "CINEMA CENTRO", "XQZ 123"):
            with self.subTest(descricao=descricao):
                self.assertIn(fecha_mes.categorizar(descricao), CATEGORIAS)

    def test_sem_diferenca_de_caixa(self):
        self.assertEqual(fecha_mes.categorizar("MERCADO BOM PRECO"),
                         fecha_mes.categorizar("mercado bom preco"))

    def test_desconhecida_e_outros(self):
        self.assertEqual(fecha_mes.categorizar("XQZ 123"), "outros")
