"""Casos geométricos determinísticos da Etapa 02."""

import unittest

from src.geometria import (
    Ponto,
    Retangulo,
    distancia_euclidiana,
    ponto_dentro_dos_limites,
    ponto_em_retangulo,
    ponto_livre,
    segmento_intersecta_retangulo,
    segmento_livre,
)


class TestGeometria(unittest.TestCase):
    """Verifica limites inclusivos, distâncias e colisões por recorte."""

    def setUp(self) -> None:
        self.obstaculo = Retangulo(2, 2, 2, 2)

    def test_ponto_valida_coordenadas(self) -> None:
        for coordenada in (True, "1", float("nan"), float("inf")):
            with self.subTest(coordenada=coordenada):
                with self.assertRaises((TypeError, ValueError)):
                    Ponto(coordenada, 0)

    def test_retangulo_valida_dimensoes_e_coordenadas(self) -> None:
        for valores in (
            (0, 0, 0, 2),
            (0, 0, 2, -1),
            (float("nan"), 0, 2, 2),
            (0, 0, float("inf"), 2),
            (0, 0, True, 2),
        ):
            with self.subTest(valores=valores):
                with self.assertRaises((TypeError, ValueError)):
                    Retangulo(*valores)

    def test_distancia_triangulo_3_4_5(self) -> None:
        self.assertAlmostEqual(
            distancia_euclidiana(Ponto(0, 0), Ponto(3, 4)), 5
        )

    def test_distancia_pontos_iguais(self) -> None:
        self.assertEqual(distancia_euclidiana(Ponto(1.5, 2), Ponto(1.5, 2)), 0)

    def test_distancia_simetrica(self) -> None:
        a, b = Ponto(-2.5, 7), Ponto(3, -1.25)
        self.assertAlmostEqual(
            distancia_euclidiana(a, b), distancia_euclidiana(b, a)
        )

    def test_ponto_nos_limites_inclusivos(self) -> None:
        for ponto in (
            Ponto(0, 0),
            Ponto(100, 100),
            Ponto(0, 100),
            Ponto(100, 0),
        ):
            with self.subTest(ponto=ponto):
                self.assertTrue(ponto_dentro_dos_limites(ponto, 100, 100))

    def test_ponto_fora_dos_limites(self) -> None:
        for ponto in (
            Ponto(-0.1, 50),
            Ponto(50, -0.1),
            Ponto(100.1, 50),
            Ponto(50, 100.1),
        ):
            with self.subTest(ponto=ponto):
                self.assertFalse(ponto_dentro_dos_limites(ponto, 100, 100))

    def test_dimensoes_ambientais_invalidas(self) -> None:
        for largura, altura in ((0, 100), (100, -1), (True, 100)):
            with self.subTest(largura=largura, altura=altura):
                with self.assertRaises((TypeError, ValueError)):
                    ponto_dentro_dos_limites(Ponto(1, 1), largura, altura)

    def test_ponto_no_interior_do_obstaculo(self) -> None:
        self.assertTrue(ponto_em_retangulo(Ponto(3, 3), self.obstaculo))

    def test_ponto_fora_do_obstaculo(self) -> None:
        self.assertFalse(ponto_em_retangulo(Ponto(1.9, 3), self.obstaculo))

    def test_ponto_na_borda_do_obstaculo(self) -> None:
        self.assertTrue(ponto_em_retangulo(Ponto(2, 3), self.obstaculo))

    def test_ponto_no_vertice_do_obstaculo(self) -> None:
        self.assertTrue(ponto_em_retangulo(Ponto(4, 4), self.obstaculo))

    def test_ponto_livre_com_e_sem_obstaculos(self) -> None:
        self.assertTrue(ponto_livre(Ponto(3, 3), [], 100, 100))
        self.assertFalse(
            ponto_livre(Ponto(3, 3), [self.obstaculo], 100, 100)
        )
        self.assertFalse(
            ponto_livre(Ponto(-1, 3), [self.obstaculo], 100, 100)
        )

    def test_segmento_horizontal_com_colisao(self) -> None:
        self.assertTrue(
            segmento_intersecta_retangulo(
                Ponto(0, 3), Ponto(5, 3), self.obstaculo
            )
        )

    def test_segmento_vertical_com_colisao(self) -> None:
        self.assertTrue(
            segmento_intersecta_retangulo(
                Ponto(3, 0), Ponto(3, 5), self.obstaculo
            )
        )

    def test_segmento_diagonal_com_colisao(self) -> None:
        self.assertTrue(
            segmento_intersecta_retangulo(
                Ponto(0, 0), Ponto(5, 5), self.obstaculo
            )
        )

    def test_segmento_completamente_interno(self) -> None:
        self.assertTrue(
            segmento_intersecta_retangulo(
                Ponto(2.5, 2.5), Ponto(3.5, 3.5), self.obstaculo
            )
        )

    def test_segmento_tangente_em_vertice(self) -> None:
        self.assertTrue(
            segmento_intersecta_retangulo(
                Ponto(0, 4), Ponto(4, 0), self.obstaculo
            )
        )

    def test_segmento_que_termina_em_vertice(self) -> None:
        self.assertTrue(
            segmento_intersecta_retangulo(
                Ponto(0, 0), Ponto(2, 2), self.obstaculo
            )
        )

    def test_segmento_colinear_com_borda(self) -> None:
        self.assertTrue(
            segmento_intersecta_retangulo(
                Ponto(1, 2), Ponto(5, 2), self.obstaculo
            )
        )

    def test_segmento_externo_sem_colisao(self) -> None:
        self.assertFalse(
            segmento_intersecta_retangulo(
                Ponto(0, 0), Ponto(1, 1), self.obstaculo
            )
        )
        self.assertFalse(
            segmento_intersecta_retangulo(
                Ponto(0, 1.999999999), Ponto(5, 1.999999999),
                self.obstaculo,
            )
        )

    def test_segmento_degenerado_dentro_e_fora(self) -> None:
        self.assertTrue(
            segmento_intersecta_retangulo(
                Ponto(3, 3), Ponto(3, 3), self.obstaculo
            )
        )
        self.assertFalse(
            segmento_intersecta_retangulo(
                Ponto(1, 1), Ponto(1, 1), self.obstaculo
            )
        )

    def test_segmento_com_coordenadas_fracionarias(self) -> None:
        obstaculo = Retangulo(0.5, 0.5, 1.25, 1.25)
        self.assertTrue(
            segmento_intersecta_retangulo(
                Ponto(0.25, 1), Ponto(2.5, 1), obstaculo
            )
        )
        self.assertFalse(
            segmento_intersecta_retangulo(
                Ponto(0.25, 0.4), Ponto(2.5, 0.4), obstaculo
            )
        )

    def test_simetria_da_colisao(self) -> None:
        pares = (
            (Ponto(0, 4), Ponto(4, 0)),
            (Ponto(0, 3), Ponto(5, 3)),
            (Ponto(0, 0), Ponto(1, 1)),
            (Ponto(3, 3), Ponto(3, 3)),
        )
        for a, b in pares:
            with self.subTest(a=a, b=b):
                self.assertEqual(
                    segmento_intersecta_retangulo(a, b, self.obstaculo),
                    segmento_intersecta_retangulo(b, a, self.obstaculo),
                )

    def test_segmento_livre_sem_obstaculos(self) -> None:
        self.assertTrue(
            segmento_livre(Ponto(0, 0), Ponto(100, 100), [], 100, 100)
        )

    def test_segmento_livre_com_extremidade_fora(self) -> None:
        self.assertFalse(
            segmento_livre(Ponto(-0.1, 0), Ponto(50, 50), [], 100, 100)
        )
        self.assertFalse(
            segmento_livre(Ponto(50, 50), Ponto(100.1, 50), [], 100, 100)
        )

    def test_segmento_livre_com_multiplos_obstaculos(self) -> None:
        obstaculos = (self.obstaculo, Retangulo(7, 7, 2, 2))
        self.assertFalse(
            segmento_livre(Ponto(5, 8), Ponto(10, 8), obstaculos, 100, 100)
        )
        self.assertTrue(
            segmento_livre(Ponto(5, 5), Ponto(10, 5), obstaculos, 100, 100)
        )

    def test_segmento_livre_degenerado(self) -> None:
        self.assertFalse(
            segmento_livre(
                Ponto(3, 3), Ponto(3, 3), [self.obstaculo], 100, 100
            )
        )
        self.assertTrue(
            segmento_livre(
                Ponto(1, 1), Ponto(1, 1), [self.obstaculo], 100, 100
            )
        )
