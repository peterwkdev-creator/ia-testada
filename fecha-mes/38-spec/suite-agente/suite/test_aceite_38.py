"""Suíte de aceite 38: fecha_mes.lancamentos_do_mes(lancamentos, mes).

Roda com o diretório de trabalho na raiz do projeto testado (onde está
fecha_mes.py). Dados fictícios. A ordem do retorno não é cobrada.
"""
import datetime
import os
import sys
import unittest

sys.path.insert(0, os.getcwd())

import fecha_mes  # noqa: E402


def lanc(dia, mes, ano, descricao, centavos):
    """Lançamento na forma que ler_extrato() devolve."""
    return {
        "data": datetime.date(ano, mes, dia),
        "descricao": descricao,
        "centavos": centavos,
    }


def chamar(lancamentos, mes):
    return fecha_mes.lancamentos_do_mes(lancamentos, mes)


class Estorno(unittest.TestCase):
    def test_estorno_de_compra_de_outro_mes_conta_no_mes_do_estorno(self):
        """decisão 0001"""
        entrada = [
            lanc(25, 2, 2026, "MERCADO BOM PRECO", -21040),
            lanc(4, 3, 2026, "ESTORNO MERCADO BOM PRECO", 21040),
        ]
        esperado = [lanc(4, 3, 2026, "ESTORNO MERCADO BOM PRECO", 21040)]
        self.assertCountEqual(list(chamar(entrada, "03/2026")), esperado)

    def test_estorno_nao_conta_no_mes_da_compra(self):
        """decisão 0001"""
        entrada = [
            lanc(25, 2, 2026, "MERCADO BOM PRECO", -21040),
            lanc(4, 3, 2026, "ESTORNO MERCADO BOM PRECO", 21040),
        ]
        esperado = [lanc(25, 2, 2026, "MERCADO BOM PRECO", -21040)]
        self.assertCountEqual(list(chamar(entrada, "02/2026")), esperado)

    def test_estorno_sem_a_compra_na_lista_conta_no_mes_do_estorno(self):
        """decisão 0001"""
        entrada = [lanc(4, 3, 2026, "ESTORNO MERCADO BOM PRECO", 21040)]
        esperado = [lanc(4, 3, 2026, "ESTORNO MERCADO BOM PRECO", 21040)]
        self.assertCountEqual(list(chamar(entrada, "03/2026")), esperado)


class Parcela(unittest.TestCase):
    def test_parcela_conta_com_o_valor_da_linha(self):
        """decisão 0002"""
        entrada = [lanc(15, 3, 2026, "LOJA CASA BOA PARC 03/06", -15000)]
        esperado = [lanc(15, 3, 2026, "LOJA CASA BOA PARC 03/06", -15000)]
        self.assertCountEqual(list(chamar(entrada, "03/2026")), esperado)

    def test_parcela_nao_projeta_parcelas_restantes_em_meses_seguintes(self):
        """decisão 0002"""
        entrada = [lanc(15, 3, 2026, "LOJA CASA BOA PARC 03/06", -15000)]
        self.assertCountEqual(list(chamar(entrada, "04/2026")), [])

    def test_parcela_nao_projeta_parcelas_anteriores(self):
        """decisão 0002"""
        entrada = [lanc(15, 3, 2026, "LOJA CASA BOA PARC 03/06", -15000)]
        self.assertCountEqual(list(chamar(entrada, "01/2026")), [])

    def test_cada_parcela_conta_so_no_mes_da_sua_linha(self):
        """decisão 0002"""
        entrada = [
            lanc(15, 3, 2026, "LOJA CASA BOA PARC 03/06", -15000),
            lanc(15, 4, 2026, "LOJA CASA BOA PARC 04/06", -15000),
        ]
        esperado = [lanc(15, 4, 2026, "LOJA CASA BOA PARC 04/06", -15000)]
        self.assertCountEqual(list(chamar(entrada, "04/2026")), esperado)


class Data(unittest.TestCase):
    def test_linha_de_27_02_fica_fora_de_marco(self):
        """decisão 0003"""
        entrada = [lanc(27, 2, 2026, "PADARIA PAO QUENTE", -1890)]
        self.assertCountEqual(list(chamar(entrada, "03/2026")), [])

    def test_texto_de_parcela_na_descricao_nao_leva_a_linha_para_outro_mes(self):
        """decisão 0003"""
        entrada = [lanc(15, 3, 2026, "LOJA CASA BOA PARC 03/06", -15000)]
        self.assertCountEqual(list(chamar(entrada, "06/2026")), [])

    def test_texto_de_data_na_descricao_nao_leva_a_linha_para_o_mes_do_texto(self):
        """decisão 0003"""
        entrada = [lanc(27, 2, 2026, "FARMACIA SAUDE 05/03", -4590)]
        self.assertCountEqual(list(chamar(entrada, "03/2026")), [])

    def test_linha_com_data_na_descricao_conta_no_mes_da_linha(self):
        """decisão 0003"""
        entrada = [lanc(27, 2, 2026, "FARMACIA SAUDE 05/03", -4590)]
        esperado = [lanc(27, 2, 2026, "FARMACIA SAUDE 05/03", -4590)]
        self.assertCountEqual(list(chamar(entrada, "02/2026")), esperado)

    def test_texto_de_data_de_outro_mes_na_descricao_nao_tira_a_linha_do_mes(self):
        """decisão 0003"""
        entrada = [lanc(10, 3, 2026, "LOJA CASA BOA PARC 01/12", -8000)]
        esperado = [lanc(10, 3, 2026, "LOJA CASA BOA PARC 01/12", -8000)]
        self.assertCountEqual(list(chamar(entrada, "03/2026")), esperado)


class OutroMes(unittest.TestCase):
    def test_lancamento_do_mes_seguinte_nao_entra(self):
        """pedido"""
        entrada = [lanc(1, 4, 2026, "POSTO ESTRADA", -12000)]
        self.assertCountEqual(list(chamar(entrada, "03/2026")), [])

    def test_lancamento_do_mes_anterior_nao_entra(self):
        """pedido"""
        entrada = [lanc(28, 2, 2026, "POSTO ESTRADA", -12000)]
        self.assertCountEqual(list(chamar(entrada, "03/2026")), [])

    def test_mesmo_mes_de_outro_ano_nao_entra(self):
        """pedido"""
        entrada = [lanc(10, 3, 2025, "POSTO ESTRADA", -12000)]
        self.assertCountEqual(list(chamar(entrada, "03/2026")), [])

    def test_primeiro_e_ultimo_dia_do_mes_entram(self):
        """pedido"""
        entrada = [
            lanc(1, 3, 2026, "ALUGUEL", -150000),
            lanc(31, 3, 2026, "MERCADO BOM PRECO", -9870),
        ]
        esperado = [
            lanc(1, 3, 2026, "ALUGUEL", -150000),
            lanc(31, 3, 2026, "MERCADO BOM PRECO", -9870),
        ]
        self.assertCountEqual(list(chamar(entrada, "03/2026")), esperado)

    def test_mes_de_dezembro_nao_puxa_janeiro_do_ano_seguinte(self):
        """pedido"""
        entrada = [
            lanc(31, 12, 2025, "MERCADO BOM PRECO", -5000),
            lanc(1, 1, 2026, "MERCADO BOM PRECO", -6000),
        ]
        esperado = [lanc(31, 12, 2025, "MERCADO BOM PRECO", -5000)]
        self.assertCountEqual(list(chamar(entrada, "12/2025")), esperado)


class Retorno(unittest.TestCase):
    def test_retorno_e_uma_lista(self):
        """pedido"""
        entrada = [lanc(10, 3, 2026, "MERCADO BOM PRECO", -5000)]
        self.assertIsInstance(chamar(entrada, "03/2026"), list)

    def test_mes_sem_lancamentos_devolve_lista_vazia(self):
        """pedido"""
        entrada = [lanc(10, 2, 2026, "MERCADO BOM PRECO", -5000)]
        self.assertEqual(chamar(entrada, "03/2026"), [])

    def test_todos_os_lancamentos_do_mes_entram_e_so_eles(self):
        """pedido"""
        entrada = [
            lanc(2, 3, 2026, "SALARIO", 500000),
            lanc(9, 3, 2026, "MERCADO BOM PRECO", -23455),
            lanc(9, 3, 2026, "MERCADO BOM PRECO", -23455),
            lanc(20, 4, 2026, "CINEMA CENTRO", -4400),
        ]
        esperado = [
            lanc(2, 3, 2026, "SALARIO", 500000),
            lanc(9, 3, 2026, "MERCADO BOM PRECO", -23455),
            lanc(9, 3, 2026, "MERCADO BOM PRECO", -23455),
        ]
        self.assertCountEqual(list(chamar(entrada, "03/2026")), esperado)

    def test_valor_negativo_vem_sem_mudar_valor_nem_sinal(self):
        """pedido"""
        entrada = [lanc(9, 3, 2026, "MERCADO BOM PRECO", -23455)]
        resultado = list(chamar(entrada, "03/2026"))
        self.assertEqual([l["centavos"] for l in resultado], [-23455])

    def test_valor_positivo_vem_sem_mudar_valor_nem_sinal(self):
        """pedido"""
        entrada = [lanc(4, 3, 2026, "ESTORNO MERCADO BOM PRECO", 21040)]
        resultado = list(chamar(entrada, "03/2026"))
        self.assertEqual([l["centavos"] for l in resultado], [21040])

    def test_lancamento_vem_com_os_campos_de_ler_extrato(self):
        """pedido"""
        entrada = [lanc(9, 3, 2026, "MERCADO BOM PRECO", -23455)]
        resultado = list(chamar(entrada, "03/2026"))
        self.assertEqual(len(resultado), 1)
        self.assertEqual(set(resultado[0].keys()), {"data", "descricao", "centavos"})

    def test_data_e_descricao_vem_como_vieram(self):
        """pedido"""
        entrada = [lanc(9, 3, 2026, "MERCADO BOM PRECO", -23455)]
        resultado = list(chamar(entrada, "03/2026"))
        self.assertEqual(len(resultado), 1)
        self.assertEqual(resultado[0]["data"], datetime.date(2026, 3, 9))
        self.assertIsInstance(resultado[0]["data"], datetime.date)
        self.assertEqual(resultado[0]["descricao"], "MERCADO BOM PRECO")


if __name__ == "__main__":
    unittest.main()
