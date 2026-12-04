"""Testes pequenos e determinísticos do PRM simplificado."""

import random
import unittest
from dataclasses import replace
from unittest.mock import patch

from src.configuracao import Configuracao
from src.geometria import Ponto, Retangulo, ponto_livre, segmento_livre
from src.grafo import Grafo
from src.mapa import Mapa, gerar_mapa
from src.prm import (
    construir_arestas,
    construir_prm,
    gerar_amostras,
    identificar_vizinhos_mais_proximos,
    validar_prm,
)


def _configuracao(**alteracoes: object) -> Configuracao:
    """Cria parâmetros reduzidos de desenvolvimento."""
    padrao = Configuracao(quantidade_obstaculos=0, n=3, k=1)
    return replace(padrao, **alteracoes)


def _mapa(configuracao: Configuracao) -> Mapa:
    """Monta mapa sem obstáculos, coerente com a configuração."""
    return Mapa(
        configuracao.largura, configuracao.altura,
        configuracao.seed, configuracao.origem, configuracao.destino, (),
    )


class GeradorSequencia:
    """Fornece coordenadas controladas a gerar_amostras."""

    def __init__(self, pontos: list[tuple[float, float]]) -> None:
        self.valores = iter(valor for ponto in pontos for valor in ponto)

    def uniform(self, minimo: float, maximo: float) -> float:
        """Devolve o próximo componente de uma amostra."""
        return next(self.valores)


class TesteAmostragem(unittest.TestCase):
    """Confere limites, obstáculos, duplicações e orçamento."""

    def test_amostras_livres_unicas_e_sem_s_g(self) -> None:
        mapa = Mapa(100, 100, 101, Ponto(5, 5), Ponto(95, 95),
                    (Retangulo(40, 40, 10, 10),))
        gerador = GeradorSequencia([
            (40, 45), (45, 45), (5, 5), (95, 95),
            (30, 30), (30, 30), (70, 70),
        ])
        amostras = gerar_amostras(mapa, 2, gerador, 7)
        self.assertEqual(amostras, (Ponto(30, 30), Ponto(70, 70)))
        self.assertEqual(len(set(amostras)), 2)
        for ponto in amostras:
            self.assertTrue(ponto_livre(
                ponto, mapa.obstaculos, mapa.largura, mapa.altura
            ))

    def test_amostra_fora_dos_limites_e_rejeitada(self) -> None:
        configuracao = _configuracao(n=1)
        gerador = GeradorSequencia([(-1, 50), (101, 50), (30, 30)])
        self.assertEqual(gerar_amostras(_mapa(configuracao), 1, gerador, 3),
                         (Ponto(30, 30),))

    def test_limite_de_tentativas_falha_sem_amostras_parciais(self) -> None:
        configuracao = _configuracao(n=2)
        gerador = GeradorSequencia([(30, 30), (30, 30)])
        with self.assertRaisesRegex(RuntimeError, "1 de 2.*2 tentativas"):
            gerar_amostras(_mapa(configuracao), 2, gerador, 2)

    def test_valores_invalidos_de_n_e_limite(self) -> None:
        mapa = _mapa(_configuracao())
        for valor in (0, -1, True, 1.5):
            with self.subTest(valor=valor):
                with self.assertRaises((TypeError, ValueError)):
                    gerar_amostras(mapa, valor, random.Random(1))
                with self.assertRaises((TypeError, ValueError)):
                    gerar_amostras(mapa, 1, random.Random(1), valor)

    def test_orcamento_padrao_usa_mil_vezes_n(self) -> None:
        mapa = _mapa(_configuracao(n=1))
        gerador = GeradorSequencia([(5, 5)] * 1000)
        with self.assertRaisesRegex(RuntimeError, "1000 tentativas"):
            gerar_amostras(mapa, 1, gerador)


class TesteVizinhos(unittest.TestCase):
    """Confere distância, exclusão do próprio vértice e desempate."""

    def setUp(self) -> None:
        self.grafo = Grafo()
        for identificador, ponto in (
            ("S", Ponto(0, 0)),
            ("V1", Ponto(1, 0)),
            ("V2", Ponto(0, 1)),
            ("G", Ponto(3, 0)),
        ):
            self.grafo.adicionar_vertice(identificador, ponto)

    def test_k_um_e_desempate_por_insercao(self) -> None:
        self.assertEqual(
            identificar_vizinhos_mais_proximos(self.grafo, "S", 1),
            ("V1",),
        )

    def test_ordem_de_distancia_e_k_maximo(self) -> None:
        self.assertEqual(
            identificar_vizinhos_mais_proximos(self.grafo, "S", 3),
            ("V1", "V2", "G"),
        )
        self.assertEqual(
            identificar_vizinhos_mais_proximos(self.grafo, "G", 3),
            ("V1", "S", "V2"),
        )

    def test_k_invalido_e_vertice_ausente(self) -> None:
        for k in (0, -1, True, 1.5, 4):
            with self.subTest(k=k):
                with self.assertRaises((TypeError, ValueError)):
                    identificar_vizinhos_mais_proximos(self.grafo, "S", k)
        with self.assertRaises(KeyError):
            identificar_vizinhos_mais_proximos(self.grafo, "X", 1)


class TesteArestas(unittest.TestCase):
    """Confere colisões analíticas e união não direcionada das escolhas."""

    def test_conexao_livre_peso_reciprocidade_sem_duplicacao(self) -> None:
        mapa = Mapa(100, 100, 101, Ponto(0, 0), Ponto(3, 4), ())
        grafo = Grafo()
        grafo.adicionar_vertice("S", mapa.origem)
        grafo.adicionar_vertice("G", mapa.destino)
        self.assertEqual(construir_arestas(grafo, mapa, 1), 1)
        self.assertEqual(construir_arestas(grafo, mapa, 1), 0)
        self.assertEqual(grafo.quantidade_arestas(), 1)
        self.assertEqual(grafo.obter_peso("S", "G"), 5.0)
        self.assertEqual(grafo.obter_peso("G", "S"), 5.0)
        grafo.validar_integridade()

    def test_rejeita_cruzamento_tangencia_e_toque_no_vertice(self) -> None:
        obstaculo = (Retangulo(40, 40, 10, 10),)
        casos = (
            (Ponto(30, 45), Ponto(60, 45)),  # atravessa
            (Ponto(30, 50), Ponto(60, 50)),  # segue a borda
            (Ponto(30, 50), Ponto(50, 30)),  # toca (40, 40)
        )
        for origem, destino in casos:
            with self.subTest(origem=origem, destino=destino):
                mapa = Mapa(100, 100, 101, origem, destino, obstaculo)
                grafo = Grafo()
                grafo.adicionar_vertice("S", origem)
                grafo.adicionar_vertice("G", destino)
                self.assertEqual(construir_arestas(grafo, mapa, 1), 0)
                self.assertEqual(grafo.quantidade_arestas(), 0)
                grafo.validar_integridade()

    def test_nao_substitui_candidato_bloqueado(self) -> None:
        mapa = Mapa(100, 100, 101, Ponto(40, 50), Ponto(19, 50),
                    (Retangulo(45, 45, 10, 10),))
        grafo = Grafo()
        for identificador, ponto in (
            ("S", mapa.origem), ("V1", Ponto(60, 50)),
            ("V2", Ponto(20, 50)), ("G", mapa.destino),
        ):
            grafo.adicionar_vertice(identificador, ponto)
        self.assertEqual(identificar_vizinhos_mais_proximos(grafo, "S", 1),
                         ("V1",))
        self.assertEqual(construir_arestas(grafo, mapa, 1), 1)
        self.assertEqual(grafo.grau("S"), 0)
        self.assertFalse(grafo.possui_aresta("S", "V2"))
        self.assertTrue(grafo.possui_aresta("V2", "G"))

    def test_escolha_nao_mutua_e_grau_pode_superar_k(self) -> None:
        mapa = Mapa(100, 100, 101, Ponto(0, 0), Ponto(100, 0), ())
        grafo = Grafo()
        for identificador, ponto in (
            ("S", mapa.origem), ("V1", Ponto(1, 0)),
            ("V2", Ponto(2, 0)), ("G", mapa.destino),
        ):
            grafo.adicionar_vertice(identificador, ponto)
        self.assertEqual(identificar_vizinhos_mais_proximos(grafo, "V1", 1),
                         ("S",))
        self.assertEqual(identificar_vizinhos_mais_proximos(grafo, "V2", 1),
                         ("V1",))
        self.assertEqual(construir_arestas(grafo, mapa, 1), 3)
        self.assertTrue(grafo.possui_aresta("V1", "V2"))
        self.assertGreater(grafo.grau("V1"), 1)
        self.assertEqual(grafo.quantidade_arestas(), 3)

    def test_par_rejeitado_e_testado_uma_vez(self) -> None:
        mapa = Mapa(100, 100, 101, Ponto(30, 45), Ponto(60, 45),
                    (Retangulo(40, 40, 10, 10),))
        grafo = Grafo()
        grafo.adicionar_vertice("S", mapa.origem)
        grafo.adicionar_vertice("G", mapa.destino)
        with patch("src.prm.segmento_livre", wraps=segmento_livre) as verificar:
            self.assertEqual(construir_arestas(grafo, mapa, 1), 0)
        self.assertEqual(verificar.call_count, 1)

    def test_k_invalido_nao_muda_grafo(self) -> None:
        mapa = Mapa(100, 100, 101, Ponto(0, 0), Ponto(3, 4), ())
        grafo = Grafo()
        grafo.adicionar_vertice("S", mapa.origem)
        grafo.adicionar_vertice("G", mapa.destino)
        for k in (0, 2, True, 1.5):
            with self.subTest(k=k):
                with self.assertRaises((TypeError, ValueError)):
                    construir_arestas(grafo, mapa, k)
        self.assertEqual(grafo.quantidade_arestas(), 0)


class TesteIntegracao(unittest.TestCase):
    """Verifica a construção completa e a auditoria espacial separada."""

    def test_construcao_em_ambiente_livre(self) -> None:
        configuracao = _configuracao(n=3, k=2, seed=7)
        mapa = _mapa(configuracao)
        grafo = construir_prm(mapa, configuracao)
        self.assertEqual(grafo.quantidade_vertices(), 5)
        self.assertEqual([v.identificador for v in grafo.listar_vertices()],
                         ["S", "V1", "V2", "V3", "G"])
        self.assertEqual(grafo.obter_vertice("S").ponto, mapa.origem)
        self.assertEqual(grafo.obter_vertice("G").ponto, mapa.destino)
        self.assertGreater(grafo.quantidade_arestas(), 0)
        self.assertIsNone(validar_prm(grafo, mapa, configuracao))

    def test_mesma_configuracao_reproduz_amostras_e_arestas(self) -> None:
        configuracao = _configuracao(n=4, k=2, seed=29)
        mapa = _mapa(configuracao)
        primeiro = construir_prm(mapa, configuracao)
        segundo = construir_prm(mapa, configuracao)
        self.assertEqual(primeiro.listar_vertices(), segundo.listar_vertices())
        self.assertEqual(primeiro.listar_arestas(), segundo.listar_arestas())

    def test_seeds_distintas_produzem_amostras_distintas(self) -> None:
        primeira = _configuracao(seed=10, n=3)
        segunda = replace(primeira, seed=11)
        pontos_a = construir_prm(_mapa(primeira), primeira).listar_vertices()
        pontos_b = construir_prm(_mapa(segunda), segunda).listar_vertices()
        self.assertNotEqual(pontos_a[1].ponto, pontos_b[1].ponto)

    def test_k_nao_muda_amostras(self) -> None:
        primeira = _configuracao(n=4, k=1)
        segunda = replace(primeira, k=3)
        mapa = _mapa(primeira)
        grafo_a = construir_prm(mapa, primeira)
        grafo_b = construir_prm(mapa, segunda)
        self.assertEqual(grafo_a.listar_vertices(), grafo_b.listar_vertices())

    def test_prefixo_das_amostras_para_n_maior(self) -> None:
        menor = _configuracao(n=2, k=1)
        maior = replace(menor, n=5)
        mapa = _mapa(menor)
        vertices_menor = construir_prm(mapa, menor).listar_vertices()
        vertices_maior = construir_prm(mapa, maior).listar_vertices()
        self.assertEqual(
            tuple(v.ponto for v in vertices_menor[1:-1]),
            tuple(v.ponto for v in vertices_maior[1:3]),
        )

    def test_estado_aleatorio_global_e_mapa_sao_preservados(self) -> None:
        configuracao = _configuracao(n=3, k=2)
        mapa = _mapa(configuracao)
        estado = random.getstate()
        construir_prm(mapa, configuracao)
        self.assertEqual(random.getstate(), estado)
        self.assertEqual(mapa, _mapa(configuracao))

    def test_alterar_n_nao_muda_mapa_gerado(self) -> None:
        menor = _configuracao(n=2, k=1, quantidade_obstaculos=1)
        maior = replace(menor, n=3)
        mapa_menor = gerar_mapa(menor)
        mapa_maior = gerar_mapa(maior)
        self.assertEqual(mapa_menor, mapa_maior)
        construir_prm(mapa_menor, menor)
        construir_prm(mapa_maior, maior)
        self.assertEqual(mapa_menor, mapa_maior)

    def test_grafo_desconectado_e_isolado_e_preservado(self) -> None:
        configuracao = _configuracao(
            n=1, k=1, origem=Ponto(5, 50), destino=Ponto(95, 50),
            quantidade_obstaculos=1,
        )
        mapa = Mapa(100, 100, configuracao.seed, configuracao.origem,
                    configuracao.destino, (Retangulo(45, 45, 10, 10),))
        with patch("src.prm.gerar_amostras", return_value=(Ponto(30, 50),)):
            grafo = construir_prm(mapa, configuracao)
        self.assertEqual(grafo.quantidade_vertices(), 3)
        self.assertEqual(grafo.quantidade_arestas(), 1)
        self.assertEqual(grafo.grau("G"), 0)
        self.assertIsNone(validar_prm(grafo, mapa, configuracao))

    def test_mapa_e_configuracao_inconsistentes_sao_rejeitados(self) -> None:
        configuracao = _configuracao(n=1)
        mapa = _mapa(configuracao)
        divergente = replace(configuracao, seed=202)
        with self.assertRaisesRegex(ValueError, "diverge"):
            construir_prm(mapa, divergente)

    def test_falha_de_amostragem_nao_retorna_grafo_parcial(self) -> None:
        configuracao = _configuracao(n=2)
        mapa = _mapa(configuracao)
        with patch("src.prm.Random", return_value=GeradorSequencia([(5, 5)])):
            with self.assertRaisesRegex(RuntimeError, "Amostragem.*incompleta"):
                construir_prm(mapa, configuracao, limite_tentativas=1)

    def test_validacao_detecta_vertice_em_obstaculo(self) -> None:
        configuracao = _configuracao(n=1, quantidade_obstaculos=1)
        mapa = Mapa(100, 100, configuracao.seed, configuracao.origem,
                    configuracao.destino, (Retangulo(40, 40, 10, 10),))
        grafo = Grafo()
        grafo.adicionar_vertice("S", mapa.origem)
        grafo.adicionar_vertice("V1", Ponto(45, 45))
        grafo.adicionar_vertice("G", mapa.destino)
        with self.assertRaisesRegex(ValueError, "V1.*não está livre"):
            validar_prm(grafo, mapa, configuracao)

    def test_validacao_detecta_aresta_em_obstaculo(self) -> None:
        configuracao = _configuracao(
            n=1, quantidade_obstaculos=1,
            origem=Ponto(30, 45), destino=Ponto(80, 45),
        )
        mapa = Mapa(100, 100, configuracao.seed, configuracao.origem,
                    configuracao.destino, (Retangulo(40, 40, 10, 10),))
        grafo = Grafo()
        grafo.adicionar_vertice("S", mapa.origem)
        grafo.adicionar_vertice("V1", Ponto(60, 45))
        grafo.adicionar_vertice("G", mapa.destino)
        grafo.adicionar_aresta("S", "V1")
        with self.assertRaisesRegex(ValueError, "aresta S-V1.*colisão"):
            validar_prm(grafo, mapa, configuracao)

    def test_validacao_detecta_contagem_ids_e_posicoes(self) -> None:
        configuracao = _configuracao(n=1)
        mapa = _mapa(configuracao)
        for identificador, ponto, mensagem in (
            (None, None, "N \\+ 2"),
            ("X", Ponto(30, 30), "IDs"),
            ("V1", Ponto(30, 30), "S ou G"),
        ):
            with self.subTest(identificador=identificador):
                grafo = Grafo()
                grafo.adicionar_vertice("S", Ponto(6, 6) if ponto else mapa.origem)
                if identificador:
                    grafo.adicionar_vertice(identificador, ponto)
                grafo.adicionar_vertice("G", mapa.destino)
                with self.assertRaisesRegex(ValueError, mensagem):
                    validar_prm(grafo, mapa, configuracao)


if __name__ == "__main__":
    unittest.main()
