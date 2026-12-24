import unittest

from fecha_mes import media_por_dia


class MediaPorDiaTest(unittest.TestCase):
    def test_divisao_exata(self):
        self.assertEqual(media_por_dia(3000, 30), 100)
        self.assertEqual(media_por_dia(0, 31), 0)

    def test_arredonda_ao_centavo_mais_proximo(self):
        self.assertEqual(media_por_dia(10, 3), 3)  # 3,33... -> 3
        self.assertEqual(media_por_dia(20, 3), 7)  # 6,66... -> 7

    def test_meio_centavo_sobe(self):
        self.assertEqual(media_por_dia(5, 2), 3)  # 2,5 -> 3
        self.assertEqual(media_por_dia(1, 2), 1)  # 0,5 -> 1
        self.assertEqual(media_por_dia(15, 10), 2)  # 1,5 -> 2
        # 2,5 -> 3: não é o arredondamento bancário do round() (que daria 2).
        self.assertEqual(media_por_dia(25, 10), 3)

    def test_negativo_e_simetrico(self):
        self.assertEqual(media_por_dia(-5, 2), -3)
        self.assertEqual(media_por_dia(-10, 3), -3)
        self.assertEqual(media_por_dia(-20, 3), -7)
        for total in range(-500, 501):
            with self.subTest(total=total):
                self.assertEqual(media_por_dia(-total, 7), -media_por_dia(total, 7))

    def test_mercado_de_marco(self):
        # -601,60 em 31 dias = -19,406... -> -19,41
        self.assertEqual(media_por_dia(-60160, 31), -1941)

    def test_valor_grande_sem_perder_precisao(self):
        self.assertEqual(media_por_dia(10**20 + 1, 2), 5 * 10**19 + 1)

    def test_devolve_int(self):
        self.assertIs(type(media_por_dia(10, 3)), int)

    def test_dias_invalidos(self):
        for dias in (0, -1, 30.0, "30", None, True):
            with self.subTest(dias=dias), self.assertRaises(ValueError):
                media_por_dia(100, dias)

    def test_total_que_nao_e_int(self):
        for total in (12.5, "1250", None, False):
            with self.subTest(total=total), self.assertRaises(ValueError):
                media_por_dia(total, 30)


if __name__ == "__main__":
    unittest.main()
