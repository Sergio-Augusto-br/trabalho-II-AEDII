"""Validação determinística dos parâmetros da Etapa 02."""

import unittest
from dataclasses import FrozenInstanceError, replace

from src.configuracao import Configuracao
from src.geometria import Ponto


class TestConfiguracao(unittest.TestCase):
    """Exercita valores padrão, limites e tipos de entrada."""

    def test_padrao(self) -> None:
        configuracao = Configuracao()
        self.assertEqual(
            (configuracao.largura, configuracao.altura), (100, 100)
        )
        self.assertEqual(configuracao.seed, 101)
        self.assertEqual(configuracao.quantidade_obstaculos, 10)
        self.assertEqual(
            (
                configuracao.dimensao_minima_obstaculos,
                configuracao.dimensao_maxima_obstaculos,
            ),
            (8, 20),
        )
        self.assertEqual(configuracao.origem, Ponto(5, 5))
        self.assertEqual(configuracao.destino, Ponto(95, 95))
        self.assertEqual((configuracao.n, configuracao.k), (100, 5))

    def test_seed_configuravel(self) -> None:
        self.assertEqual(Configuracao(seed=202).seed, 202)
        self.assertEqual(Configuracao(seed=-7).seed, -7)

    def test_n_e_k_configuraveis(self) -> None:
        configuracao = Configuracao(n=1, k=2)
        self.assertEqual((configuracao.n, configuracao.k), (1, 2))
        self.assertEqual(replace(configuracao, n=20, k=21).k, 21)

    def test_origem_e_destino_configuraveis(self) -> None:
        configuracao = Configuracao(
            origem=(0, 0), destino=Ponto(100, 100)
        )
        self.assertEqual(configuracao.origem, Ponto(0, 0))
        self.assertEqual(configuracao.destino, Ponto(100, 100))
        self.assertIsInstance(configuracao.origem, Ponto)

    def test_configuracao_imutavel(self) -> None:
        with self.assertRaises(FrozenInstanceError):
            Configuracao().seed = 200

    def test_origem_fora_do_ambiente(self) -> None:
        for origem in ((-0.1, 5), (100.1, 5), (5, 101)):
            with self.subTest(origem=origem):
                with self.assertRaisesRegex(ValueError, "origem"):
                    Configuracao(origem=origem)

    def test_destino_fora_do_ambiente(self) -> None:
        for destino in ((-1, 95), (95, -1), (95, 101)):
            with self.subTest(destino=destino):
                with self.assertRaisesRegex(ValueError, "destino"):
                    Configuracao(destino=destino)

    def test_origem_igual_ao_destino(self) -> None:
        with self.assertRaisesRegex(ValueError, "distintos"):
            Configuracao(origem=(20, 20), destino=Ponto(20, 20))

    def test_n_invalido(self) -> None:
        for n in (0, -1):
            with self.subTest(n=n):
                with self.assertRaisesRegex(ValueError, "N"):
                    Configuracao(n=n)

    def test_k_invalido(self) -> None:
        for k in (0, -1):
            with self.subTest(k=k):
                with self.assertRaisesRegex(ValueError, "K"):
                    Configuracao(k=k)

    def test_k_superior_a_n_mais_um(self) -> None:
        with self.assertRaisesRegex(ValueError, "N \\+ 1"):
            Configuracao(n=1, k=3)

    def test_dimensoes_ambientais_invalidas(self) -> None:
        for valores in (
            {"largura": 0},
            {"altura": -1},
            {"largura": 99},
            {"altura": 101},
        ):
            with self.subTest(valores=valores):
                with self.assertRaises(ValueError):
                    Configuracao(**valores)

    def test_quantidade_obstaculos_nao_negativa(self) -> None:
        self.assertEqual(
            Configuracao(quantidade_obstaculos=0).quantidade_obstaculos, 0
        )
        with self.assertRaisesRegex(ValueError, "obstáculos"):
            Configuracao(quantidade_obstaculos=-1)

    def test_dimensoes_obstaculos_invalidas(self) -> None:
        for valores in (
            {"dimensao_minima_obstaculos": 0},
            {"dimensao_maxima_obstaculos": -1},
            {"dimensao_minima_obstaculos": 21},
            {"dimensao_maxima_obstaculos": 101},
        ):
            with self.subTest(valores=valores):
                with self.assertRaises(ValueError):
                    Configuracao(**valores)

    def test_dimensao_obstaculo_igual_ao_ambiente(self) -> None:
        self.assertEqual(
            Configuracao(dimensao_maxima_obstaculos=100)
            .dimensao_maxima_obstaculos,
            100,
        )

    def test_valores_nao_finitos(self) -> None:
        for valores in (
            {"largura": float("nan")},
            {"altura": float("inf")},
            {"dimensao_minima_obstaculos": float("-inf")},
            {"dimensao_maxima_obstaculos": float("nan")},
            {"origem": (float("nan"), 5)},
            {"destino": (95, float("inf"))},
        ):
            with self.subTest(valores=valores):
                with self.assertRaises(ValueError):
                    Configuracao(**valores)

    def test_booleanos_rejeitados(self) -> None:
        for valores in (
            {"largura": True},
            {"altura": False},
            {"seed": True},
            {"quantidade_obstaculos": False},
            {"dimensao_minima_obstaculos": True},
            {"dimensao_maxima_obstaculos": False},
            {"origem": (True, 5)},
            {"destino": (95, False)},
            {"n": True},
            {"k": False},
        ):
            with self.subTest(valores=valores):
                with self.assertRaises(TypeError):
                    Configuracao(**valores)

    def test_tipos_incompativeis(self) -> None:
        for valores in (
            {"seed": 1.5},
            {"seed": "101"},
            {"quantidade_obstaculos": 2.5},
            {"n": 3.0},
            {"k": "5"},
            {"largura": "100"},
            {"dimensao_minima_obstaculos": 1 + 2j},
            {"origem": [5, 5]},
            {"destino": (95,)},
            {"origem": ("5", 5)},
        ):
            with self.subTest(valores=valores):
                with self.assertRaises(TypeError):
                    Configuracao(**valores)
