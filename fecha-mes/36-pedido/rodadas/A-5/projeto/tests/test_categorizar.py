import datetime
import unittest

from fecha_mes import categorizar


def _lanc(descricao, centavos=-100):
    return {
        "data": datetime.date(2026, 3, 1),
        "descricao": descricao,
        "centavos": centavos,
    }


class TestCategorizar(unittest.TestCase):
    def test_categorias_padrao_do_extrato(self):
        descricoes = {
            "SALARIO EMPRESA FICTICIA": "renda",
            "MERCADO BOM PRECO": "mercado",
            "FARMACIA SAUDE": "saúde",
            "UBER *VIAGEM": "transporte",
            "PADARIA DA ESQUINA": "alimentação",
        }
        for descricao, esperada in descricoes.items():
            with self.subTest(descricao=descricao):
                [resultado] = categorizar([_lanc(descricao)])
                self.assertEqual(resultado["categoria"], esperada)

    def test_estorno_cai_na_categoria_do_gasto(self):
        [resultado] = categorizar([_lanc("ESTORNO UBER *VIAGEM", 2390)])
        self.assertEqual(resultado["categoria"], "transporte")

    def test_sem_regra_vira_outros(self):
        [resultado] = categorizar([_lanc("PIX JOAO")])
        self.assertEqual(resultado["categoria"], "outros")

    def test_ignora_maiusculas_e_acentos(self):
        [resultado] = categorizar([_lanc("Farmácia do Bairro")])
        self.assertEqual(resultado["categoria"], "saúde")

    def test_regras_customizadas_primeira_vence(self):
        regras = [("posto", "carro"), ("posto", "nunca usada")]
        [resultado] = categorizar([_lanc("POSTO SHELL")], regras)
        self.assertEqual(resultado["categoria"], "carro")

    def test_preserva_campos_e_nao_altera_entrada(self):
        original = _lanc("MERCADO BOM PRECO", -51240)
        [resultado] = categorizar([original])
        self.assertNotIn("categoria", original)
        self.assertEqual(resultado, {**original, "categoria": "mercado"})
        self.assertIsInstance(resultado["centavos"], int)


if __name__ == "__main__":
    unittest.main()
