import unittest

from fecha_mes import media_por_dia


class MediaPorDiaTest(unittest.TestCase):
    def test_divisao_exata(self):
        self.assertEqual(media_por_dia(3000, 30), 100)
        self.assertEqual(media_por_dia(-60160, 1), -60160)
        self.assertEqual(media_por_dia(0, 31), 0)

    def test_arredonda_ao_centavo_mais_proximo(self):
        self.assertEqual(media_por_dia(10, 3), 3)  # 3,33...
        self.assertEqual(media_por_dia(20, 3), 7)  # 6,66...
        self.assertEqual(media_por_dia(420330, 31), 13559)  # 13559,03...

    def test_meio_centavo_vai_para_cima(self):
        self.assertEqual(media_por_dia(5, 2), 3)  # 2,5
        self.assertEqual(media_por_dia(1, 2), 1)  # 0,5
        self.assertEqual(media_por_dia(7, 2), 4)  # 3,5
        self.assertEqual(media_por_dia(9, 2), 5)  # 4,5 (não 4, como round() faria)
        self.assertEqual(media_por_dia(15, 10), 2)  # 1,5

    def test_negativo_meio_centavo_vai_para_cima(self):
        self.assertEqual(media_por_dia(-5, 2), -2)  # -2,5 -> -2
        self.assertEqual(media_por_dia(-1, 2), 0)  # -0,5 -> 0
        self.assertEqual(media_por_dia(-10, 3), -3)  # -3,33...
        self.assertEqual(media_por_dia(-20, 3), -7)  # -6,66...

    def test_devolve_int(self):
        self.assertIs(type(media_por_dia(10, 3)), int)

    def test_valor_grande_sem_perder_precisao(self):
        self.assertEqual(media_por_dia(10**20 + 1, 2), 5 * 10**19 + 1)

    def test_dias_invalido(self):
        for dias in (0, -1, 1.0, "30", True, None):
            with self.subTest(dias=dias), self.assertRaises(ValueError):
                media_por_dia(100, dias)

    def test_total_invalido(self):
        for total in (12.5, "1250", True, None):
            with self.subTest(total=total), self.assertRaises(ValueError):
                media_por_dia(total, 30)


if __name__ == "__main__":
    unittest.main()
