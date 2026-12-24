import unittest

from fecha_mes import media_por_dia


class MediaPorDiaTest(unittest.TestCase):
    def test_divisao_exata(self):
        self.assertEqual(media_por_dia(3100, 31), 100)
        self.assertEqual(media_por_dia(0, 30), 0)

    def test_arredonda_ao_centavo_mais_proximo(self):
        self.assertEqual(media_por_dia(1000, 3), 333)  # 333,33...
        self.assertEqual(media_por_dia(2000, 3), 667)  # 666,66...

    def test_meio_centavo_vai_para_cima(self):
        self.assertEqual(media_por_dia(5, 2), 3)  # 2,5
        self.assertEqual(media_por_dia(1, 2), 1)  # 0,5
        self.assertEqual(media_por_dia(7, 2), 4)  # 3,5 (não vai para o par)
        self.assertEqual(media_por_dia(15, 10), 2)  # 1,5

    def test_negativo_arredonda_simetrico(self):
        self.assertEqual(media_por_dia(-5, 2), -3)
        self.assertEqual(media_por_dia(-1000, 3), -333)
        self.assertEqual(media_por_dia(-2000, 3), -667)

    def test_exemplo_de_marco(self):
        self.assertEqual(media_por_dia(420330, 31), 13559)  # 13559,03...
        self.assertEqual(media_por_dia(-60160, 31), -1941)  # -1940,64...

    def test_valor_grande_sem_perder_precisao(self):
        self.assertEqual(media_por_dia(10**20 + 1, 2), 5 * 10**19 + 1)

    def test_devolve_int(self):
        self.assertIs(type(media_por_dia(1000, 3)), int)

    def test_total_que_nao_e_int(self):
        for total in (12.5, "1250", None, True):
            with self.subTest(total=total), self.assertRaises(ValueError):
                media_por_dia(total, 30)

    def test_dias_invalido(self):
        for dias in (0, -1, 2.0, "30", None, True):
            with self.subTest(dias=dias), self.assertRaises(ValueError):
                media_por_dia(100, dias)


if __name__ == "__main__":
    unittest.main()
