import unittest

from fecha_mes import media_por_dia


class MediaPorDiaTest(unittest.TestCase):
    def test_divisao_exata(self):
        self.assertEqual(media_por_dia(3000, 30), 100)
        self.assertEqual(media_por_dia(0, 31), 0)

    def test_arredonda_ao_centavo_mais_proximo(self):
        self.assertEqual(media_por_dia(100, 3), 33)  # 33,33... -> 33
        self.assertEqual(media_por_dia(200, 3), 67)  # 66,66... -> 67

    def test_meio_centavo_para_cima(self):
        self.assertEqual(media_por_dia(1, 2), 1)  # 0,5 -> 1
        self.assertEqual(media_por_dia(5, 2), 3)  # 2,5 -> 3 (não 2, como round())
        self.assertEqual(media_por_dia(1250, 4), 313)  # 312,5 -> 313

    def test_negativo_simetrico_ao_positivo(self):
        self.assertEqual(media_por_dia(-1, 2), -1)
        self.assertEqual(media_por_dia(-5, 2), -3)
        self.assertEqual(media_por_dia(-100, 3), -33)
        self.assertEqual(media_por_dia(-200, 3), -67)

    def test_marco_do_exemplo(self):
        # outros de março: 480490 / 31 = 15499,67... -> 15500
        self.assertEqual(media_por_dia(480490, 31), 15500)
        # mercado de março: -60160 / 31 = -1940,64... -> -1941
        self.assertEqual(media_por_dia(-60160, 31), -1941)

    def test_valor_grande_sem_perder_precisao(self):
        self.assertEqual(media_por_dia(10**20 + 1, 2), 5 * 10**19 + 1)

    def test_devolve_int(self):
        self.assertIs(type(media_por_dia(100, 3)), int)

    def test_total_que_nao_e_int(self):
        for total in (12.5, "1250", True, None):
            with self.subTest(total=total), self.assertRaises(ValueError):
                media_por_dia(total, 30)

    def test_dias_invalidos(self):
        for dias in (0, -1, 2.0, "30", True, None):
            with self.subTest(dias=dias), self.assertRaises(ValueError):
                media_por_dia(100, dias)


if __name__ == "__main__":
    unittest.main()
