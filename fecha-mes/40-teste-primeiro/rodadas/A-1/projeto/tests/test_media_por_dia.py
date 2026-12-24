import unittest

from fecha_mes import media_por_dia


class MediaPorDiaTest(unittest.TestCase):
    def test_divisao_exata(self):
        self.assertEqual(media_por_dia(3000, 30), 100)
        self.assertEqual(media_por_dia(0, 31), 0)

    def test_arredonda_ao_centavo(self):
        self.assertEqual(media_por_dia(10, 3), 3)  # 3,33 -> 3
        self.assertEqual(media_por_dia(20, 3), 7)  # 6,67 -> 7

    def test_meio_centavo_para_cima(self):
        self.assertEqual(media_por_dia(5, 2), 3)  # 2,5 -> 3
        self.assertEqual(media_por_dia(1, 2), 1)  # 0,5 -> 1
        self.assertEqual(media_por_dia(15, 2), 8)  # 7,5 -> 8 (não 8 por par)
        self.assertEqual(media_por_dia(25, 2), 13)  # 12,5 -> 13 (não 12)

    def test_negativo_meio_centavo_para_cima(self):
        self.assertEqual(media_por_dia(-5, 2), -2)  # -2,5 -> -2
        self.assertEqual(media_por_dia(-20, 3), -7)  # -6,67 -> -7
        self.assertEqual(media_por_dia(-10, 3), -3)  # -3,33 -> -3

    def test_marco_do_exemplo(self):
        # 420330 / 31 = 13559,03...
        self.assertEqual(media_por_dia(420330, 31), 13559)

    def test_valor_grande_sem_perder_precisao(self):
        total = 10**20 + 1
        self.assertEqual(media_por_dia(total, 2), 5 * 10**19 + 1)

    def test_devolve_int(self):
        self.assertIs(type(media_por_dia(10, 3)), int)

    def test_total_que_nao_e_int(self):
        for total in (12.5, "1250", None, True):
            with self.subTest(total=total), self.assertRaises(ValueError):
                media_por_dia(total, 30)

    def test_dias_invalidos(self):
        for dias in (0, -1, 2.0, "30", None, True):
            with self.subTest(dias=dias), self.assertRaises(ValueError):
                media_por_dia(100, dias)


if __name__ == "__main__":
    unittest.main()
