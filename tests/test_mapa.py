"""Testes determinísticos da geração e validação de mapas."""

import random
import unittest
from dataclasses import replace
from unittest.mock import patch

from src.configuracao import Configuracao
from src.geometria import Ponto, Retangulo, segmento_livre
from src.mapa import (
    Mapa,
    existe_caminho_fisico,
    gerar_mapa,
    gerar_obstaculos,
    validar_mapa,
)


def _mapa(
    obstaculos: tuple[Retangulo, ...] | list[Retangulo] = (),
    origem: Ponto = Ponto(5, 5),
    destino: Ponto = Ponto(95, 95),
) -> Mapa:
    return Mapa(100, 100, 101, origem, destino, obstaculos)


class TestGeracaoObstaculos(unittest.TestCase):
    """Confere a quantidade, os limites e a sequência pseudoaleatória."""

    def test_quantidade_dimensoes_limites_e_posicoes_livres(self) -> None:
        configuracao = Configuracao(seed=101)
        obstaculos = gerar_obstaculos(configuracao)
        self.assertEqual(len(obstaculos), 10)
        for obstaculo in obstaculos:
            with self.subTest(obstaculo=obstaculo):
                self.assertGreaterEqual(obstaculo.largura, 8)
                self.assertLessEqual(obstaculo.largura, 20)
                self.assertGreaterEqual(obstaculo.altura, 8)
                self.assertLessEqual(obstaculo.altura, 20)
                self.assertGreaterEqual(obstaculo.x, 0)
                self.assertGreaterEqual(obstaculo.y, 0)
                self.assertLessEqual(
                    obstaculo.x + obstaculo.largura, 100
                )
                self.assertLessEqual(
                    obstaculo.y + obstaculo.altura, 100
                )
        validar_mapa(_mapa(obstaculos), configuracao)

    def test_zero_obstaculos(self) -> None:
        configuracao = Configuracao(quantidade_obstaculos=0)
        self.assertEqual(gerar_obstaculos(configuracao), ())
        self.assertEqual(gerar_mapa(configuracao).obstaculos, ())

    def test_configuracao_impossivel_e_limite_por_obstaculo(self) -> None:
        configuracao = Configuracao(
            quantidade_obstaculos=1,
            dimensao_minima_obstaculos=100,
            dimensao_maxima_obstaculos=100,
        )
        with self.assertRaisesRegex(RuntimeError, "obstáculo 1"):
            gerar_obstaculos(
                configuracao, limite_tentativas_por_obstaculo=2
            )
        with self.assertRaisesRegex(RuntimeError, "2 tentativas"):
            gerar_mapa(
                configuracao,
                limite_tentativas_mapa=2,
                limite_tentativas_por_obstaculo=2,
            )

    def test_limites_de_tentativas_invalidos(self) -> None:
        configuracao = Configuracao(quantidade_obstaculos=0)
        for limite in (0, -1, True, 1.5):
            with self.subTest(limite=limite):
                with self.assertRaises((TypeError, ValueError)):
                    gerar_obstaculos(
                        configuracao,
                        limite_tentativas_por_obstaculo=limite,
                    )
                with self.assertRaises((TypeError, ValueError)):
                    gerar_mapa(
                        configuracao, limite_tentativas_mapa=limite
                    )


class TestValidacaoEstrutural(unittest.TestCase):
    """Separa integridade do mapa da sua conectividade."""

    def test_mapa_valido_e_obstaculos_imutaveis(self) -> None:
        entrada = [Retangulo(40, 40, 8, 8)]
        mapa = _mapa(entrada)
        entrada.append(Retangulo(60, 60, 8, 8))
        self.assertEqual(len(mapa.obstaculos), 1)
        self.assertIsInstance(mapa.obstaculos, tuple)
        self.assertIsNone(validar_mapa(mapa))

    def test_origem_ocupada(self) -> None:
        with self.assertRaisesRegex(ValueError, "origem.*ocupada"):
            validar_mapa(_mapa((Retangulo(0, 0, 10, 10),)))

    def test_destino_ocupado(self) -> None:
        with self.assertRaisesRegex(ValueError, "destino.*ocupado"):
            validar_mapa(_mapa((Retangulo(90, 90, 10, 10),)))

    def test_obstaculo_fora_dos_limites(self) -> None:
        for obstaculo in (
            Retangulo(-1, 20, 8, 8),
            Retangulo(20, -1, 8, 8),
            Retangulo(95, 20, 8, 8),
            Retangulo(20, 95, 8, 8),
        ):
            with self.subTest(obstaculo=obstaculo):
                with self.assertRaisesRegex(ValueError, "fora"):
                    validar_mapa(_mapa((obstaculo,)))

    def test_obstaculos_sobrepostos_permitidos(self) -> None:
        mapa = _mapa((
            Retangulo(40, 40, 10, 10),
            Retangulo(45, 45, 10, 10),
        ))
        self.assertIsNone(validar_mapa(mapa))

    def test_quantidade_inconsistente(self) -> None:
        with self.assertRaisesRegex(ValueError, "quantidade"):
            validar_mapa(_mapa(()), Configuracao())

    def test_mapa_divergente_da_configuracao(self) -> None:
        configuracao = Configuracao(quantidade_obstaculos=0)
        with self.assertRaisesRegex(ValueError, "diverge"):
            validar_mapa(_mapa(()), replace(configuracao, seed=102))
        with self.assertRaisesRegex(ValueError, "dimensões"):
            validar_mapa(
                _mapa((Retangulo(40, 40, 2, 2),)),
                replace(configuracao, quantidade_obstaculos=1),
            )

    def test_posicoes_e_dimensoes_invalidas(self) -> None:
        casos = (
            Mapa(99, 100, 101, Ponto(5, 5), Ponto(95, 95), ()),
            _mapa((), Ponto(-1, 5)),
            _mapa((), destino=Ponto(101, 95)),
            _mapa((), Ponto(5, 5), Ponto(5, 5)),
        )
        for mapa in casos:
            with self.subTest(mapa=mapa):
                with self.assertRaises(ValueError):
                    validar_mapa(mapa)


class TestConectividadeFisica(unittest.TestCase):
    """Exercita a grade auxiliar com geometrias de resultado conhecido."""

    def test_sem_obstaculos_e_conexao_direta(self) -> None:
        self.assertTrue(existe_caminho_fisico(_mapa(())))
        self.assertTrue(
            existe_caminho_fisico(
                _mapa((Retangulo(80, 10, 8, 8),))
            )
        )

    def test_direto_bloqueado_mas_desvio_livre(self) -> None:
        mapa = _mapa((Retangulo(45, 45, 10, 10),))
        self.assertFalse(
            segmento_livre(
                mapa.origem, mapa.destino, mapa.obstaculos, 100, 100
            )
        )
        self.assertTrue(existe_caminho_fisico(mapa))

    def test_barreira_completa(self) -> None:
        self.assertFalse(
            existe_caminho_fisico(
                _mapa((Retangulo(0, 49, 100, 2),))
            )
        )

    def test_origem_isolada(self) -> None:
        anel = (
            Retangulo(3, 3, 1, 4),
            Retangulo(6, 3, 1, 4),
            Retangulo(4, 3, 2, 1),
            Retangulo(4, 6, 2, 1),
        )
        mapa = _mapa(anel)
        validar_mapa(mapa)
        self.assertFalse(existe_caminho_fisico(mapa))

    def test_destino_isolado(self) -> None:
        anel = (
            Retangulo(93, 93, 1, 4),
            Retangulo(96, 93, 1, 4),
            Retangulo(94, 93, 2, 1),
            Retangulo(94, 96, 2, 1),
        )
        mapa = _mapa(anel)
        validar_mapa(mapa)
        self.assertFalse(existe_caminho_fisico(mapa))

    def test_corredor_e_influencia_da_resolucao(self) -> None:
        mapa = _mapa((
            Retangulo(0, 40, 49, 20),
            Retangulo(51, 40, 49, 20),
        ))
        self.assertTrue(existe_caminho_fisico(mapa, resolucao=1))
        self.assertFalse(existe_caminho_fisico(mapa, resolucao=4))

    def test_extremos_livres_mas_segmento_bloqueado(self) -> None:
        mapa = _mapa(
            (Retangulo(0.4, 0, 0.2, 100),),
            Ponto(0, 50),
            Ponto(1, 50),
        )
        validar_mapa(mapa)
        self.assertFalse(existe_caminho_fisico(mapa))

    def test_origem_e_destino_fracionarios(self) -> None:
        mapa = _mapa(
            (Retangulo(45, 45, 10, 10),),
            Ponto(5.25, 5.25),
            Ponto(95.75, 95.75),
        )
        self.assertTrue(existe_caminho_fisico(mapa))

    def test_origem_e_destino_nos_limites(self) -> None:
        mapa = _mapa(
            (Retangulo(45, 45, 10, 10),),
            Ponto(0, 0),
            Ponto(100, 100),
        )
        self.assertTrue(existe_caminho_fisico(mapa))

    def test_resolucao_invalida(self) -> None:
        for resolucao in (0, -1, True, float("nan"), float("inf"), "1"):
            with self.subTest(resolucao=resolucao):
                with self.assertRaises((TypeError, ValueError)):
                    existe_caminho_fisico(_mapa(()), resolucao)

    def test_grade_excessivamente_densa(self) -> None:
        mapa = _mapa((Retangulo(45, 45, 10, 10),))
        with self.assertRaisesRegex(ValueError, "1.000.000"):
            existe_caminho_fisico(mapa, resolucao=0.01)


class TestGeracaoMapa(unittest.TestCase):
    """Confere os descartes, os limites e a independência do RNG global."""

    def test_retorna_mapa_valido_e_preserva_parametros(self) -> None:
        configuracao = Configuracao(seed=101)
        mapa = gerar_mapa(configuracao)
        self.assertEqual(len(mapa.obstaculos), 10)
        self.assertEqual(mapa.seed, configuracao.seed)
        self.assertEqual(mapa.origem, configuracao.origem)
        self.assertEqual(mapa.destino, configuracao.destino)
        self.assertIsNone(validar_mapa(mapa, configuracao))
        self.assertTrue(existe_caminho_fisico(mapa))
        self.assertEqual(configuracao, Configuracao(seed=101))

    def test_mesma_seed_reproduz_mapa(self) -> None:
        configuracao = Configuracao(seed=101)
        self.assertEqual(gerar_mapa(configuracao), gerar_mapa(configuracao))

    def test_seeds_distintas_geram_mapas_distintos(self) -> None:
        self.assertNotEqual(
            gerar_mapa(Configuracao(seed=101)).obstaculos,
            gerar_mapa(Configuracao(seed=102)).obstaculos,
        )

    def test_n_e_k_nao_alteram_mapa(self) -> None:
        base = Configuracao(seed=101, n=10, k=5)
        outro = replace(base, n=200, k=15)
        self.assertEqual(
            gerar_mapa(base).obstaculos,
            gerar_mapa(outro).obstaculos,
        )

    def test_nao_modifica_estado_aleatorio_global(self) -> None:
        estado_antes = random.getstate()
        gerar_mapa(Configuracao(seed=101))
        self.assertEqual(random.getstate(), estado_antes)

    def test_rejeita_candidato_sem_caminho_e_aceita_proximo(self) -> None:
        configuracao = Configuracao(
            quantidade_obstaculos=1,
            dimensao_minima_obstaculos=2,
            dimensao_maxima_obstaculos=100,
        )
        barreira = (Retangulo(0, 49, 100, 2),)
        livre = (Retangulo(40, 40, 2, 2),)
        with patch(
            "src.mapa.gerar_obstaculos", side_effect=(barreira, livre)
        ) as gerar:
            mapa = gerar_mapa(configuracao, limite_tentativas_mapa=2)
        self.assertEqual(gerar.call_count, 2)
        self.assertIs(gerar.call_args_list[0].args[1],
                      gerar.call_args_list[1].args[1])
        self.assertEqual(mapa.obstaculos, livre)

    def test_rejeita_candidato_estruturalmente_invalido(self) -> None:
        configuracao = Configuracao(
            quantidade_obstaculos=1,
            dimensao_minima_obstaculos=2,
            dimensao_maxima_obstaculos=2,
        )
        valido = (Retangulo(40, 40, 2, 2),)
        with patch(
            "src.mapa.gerar_obstaculos", side_effect=((), valido)
        ) as gerar:
            mapa = gerar_mapa(configuracao, limite_tentativas_mapa=2)
        self.assertEqual(gerar.call_count, 2)
        self.assertEqual(mapa.obstaculos, valido)

    def test_limite_de_mapas_sem_caminho(self) -> None:
        configuracao = Configuracao(
            quantidade_obstaculos=1,
            dimensao_minima_obstaculos=2,
            dimensao_maxima_obstaculos=100,
        )
        barreira = (Retangulo(0, 49, 100, 2),)
        with patch("src.mapa.gerar_obstaculos", return_value=barreira):
            with self.assertRaisesRegex(RuntimeError, "2 tentativas"):
                gerar_mapa(configuracao, limite_tentativas_mapa=2)

    def test_reproducao_apos_rejeicao(self) -> None:
        configuracao = Configuracao(
            quantidade_obstaculos=1,
            dimensao_minima_obstaculos=2,
            dimensao_maxima_obstaculos=100,
        )

        def executar() -> Mapa:
            geradores = []
            chamadas = 0

            def candidato(config, gerador, limite):
                nonlocal chamadas
                geradores.append(gerador)
                chamadas += 1
                deslocamento = gerador.uniform(0, 1)
                if chamadas == 1:
                    return (Retangulo(0, 49, 100, 2),)
                return (Retangulo(40 + deslocamento, 40, 2, 2),)

            with patch("src.mapa.gerar_obstaculos", side_effect=candidato):
                mapa = gerar_mapa(configuracao, limite_tentativas_mapa=2)
            self.assertEqual(chamadas, 2)
            self.assertIs(geradores[0], geradores[1])
            return mapa

        self.assertEqual(executar(), executar())
