"""Casos pequenos e determinísticos para métricas e seus intervalos de tempo."""

import math
import unittest
from dataclasses import FrozenInstanceError, replace
from unittest.mock import patch

from src.buscas import busca_em_largura, busca_em_profundidade, dijkstra
from src.configuracao import Configuracao
from src.geometria import Ponto
from src.grafo import Grafo
from src.mapa import gerar_mapa
from src.metricas import (
    MetricasBusca,
    MetricasGrafo,
    calcular_metricas_busca,
    calcular_metricas_grafo,
    medir_busca,
    medir_construcao_prm,
    medir_todas_buscas,
    tempo_ns_para_ms,
)


def criar_grafo_comparativo() -> Grafo:
    """Oferece uma rota com menos arestas e outra geometricamente menor."""
    grafo = Grafo()
    for identificador, ponto in (
        ("S", Ponto(0, 0)),
        ("A", Ponto(0, 10)),
        ("B", Ponto(3, 0)),
        ("C", Ponto(7, 0)),
        ("G", Ponto(10, 0)),
    ):
        grafo.adicionar_vertice(identificador, ponto)
    for origem, destino in (
        ("S", "B"), ("S", "A"), ("B", "C"),
        ("C", "G"), ("A", "G"),
    ):
        grafo.adicionar_aresta(origem, destino)
    return grafo


class TestMetricasGrafo(unittest.TestCase):
    def test_grafo_vazio(self) -> None:
        self.assertEqual(calcular_metricas_grafo(Grafo()), MetricasGrafo(0, 0, 0.0))

    def test_vertice_isolado(self) -> None:
        grafo = Grafo()
        grafo.adicionar_vertice("S", Ponto(0, 0))
        self.assertEqual(calcular_metricas_grafo(grafo), MetricasGrafo(1, 0, 0.0))

    def test_uma_aresta_nao_direcionada_contada_uma_vez(self) -> None:
        grafo = Grafo()
        grafo.adicionar_vertice("S", Ponto(0, 0))
        grafo.adicionar_vertice("G", Ponto(3, 4))
        grafo.adicionar_aresta("S", "G")
        grafo.adicionar_aresta("G", "S")
        self.assertEqual(calcular_metricas_grafo(grafo), MetricasGrafo(2, 1, 1.0))

    def test_multiplas_conexoes_e_soma_dos_graus(self) -> None:
        grafo = criar_grafo_comparativo()
        metricas = calcular_metricas_grafo(grafo)
        self.assertEqual(
            (metricas.quantidade_vertices, metricas.quantidade_arestas),
            (5, 5),
        )
        self.assertEqual(metricas.grau_medio, 2.0)
        self.assertEqual(
            sum(grafo.grau(v.identificador) for v in grafo.listar_vertices()),
            2 * metricas.quantidade_arestas,
        )

    def test_grafo_desconectado_preserva_isolados(self) -> None:
        grafo = Grafo()
        for i in range(4):
            grafo.adicionar_vertice(str(i), Ponto(i, 0))
        grafo.adicionar_aresta("0", "1")
        self.assertEqual(calcular_metricas_grafo(grafo), MetricasGrafo(4, 1, 0.5))

    def test_registro_imutavel_e_tipo_invalido(self) -> None:
        metricas = calcular_metricas_grafo(Grafo())
        with self.assertRaises(FrozenInstanceError):
            metricas.quantidade_vertices = 1
        with self.assertRaises(TypeError):
            calcular_metricas_grafo(None)


class TestMetricasBusca(unittest.TestCase):
    def setUp(self) -> None:
        self.grafo = criar_grafo_comparativo()

    def test_bfs_sucesso_e_distancia_nao_arredondada(self) -> None:
        resultado = busca_em_largura(self.grafo, "S", "G")
        metricas = calcular_metricas_busca(resultado, 123)
        self.assertIs(metricas.resultado, resultado)
        self.assertEqual(metricas.algoritmo, "BFS")
        self.assertTrue(metricas.sucesso)
        self.assertEqual(metricas.quantidade_visitados, len(resultado.ordem_visitados))
        self.assertEqual(metricas.quantidade_vertices_caminho, 3)
        self.assertEqual(metricas.quantidade_arestas_caminho, 2)
        self.assertEqual(metricas.distancia_total, 10 + math.sqrt(200))
        self.assertEqual(metricas.tempo_execucao_ns, 123)

    def test_dfs_sucesso(self) -> None:
        resultado = busca_em_profundidade(self.grafo, "S", "G")
        metricas = calcular_metricas_busca(resultado, 0)
        self.assertEqual(metricas.algoritmo, "DFS")
        self.assertEqual(metricas.resultado.caminho, ("S", "B", "C", "G"))
        self.assertEqual(metricas.quantidade_visitados, 4)
        self.assertEqual(metricas.quantidade_vertices_caminho, 4)
        self.assertEqual(metricas.quantidade_arestas_caminho, 3)
        self.assertEqual(metricas.distancia_total, 10.0)

    def test_dijkstra_sucesso(self) -> None:
        resultado = dijkstra(self.grafo, "S", "G")
        metricas = calcular_metricas_busca(resultado, 0)
        self.assertEqual(metricas.algoritmo, "Dijkstra")
        self.assertEqual(metricas.resultado.caminho, ("S", "B", "C", "G"))
        self.assertEqual(metricas.distancia_total, 10.0)
        self.assertEqual(metricas.quantidade_visitados, len(resultado.ordem_visitados))

    def test_ausencia_de_caminho_preserva_visitados_e_none(self) -> None:
        grafo = Grafo()
        grafo.adicionar_vertice("S", Ponto(0, 0))
        grafo.adicionar_vertice("G", Ponto(1, 0))
        for busca in (busca_em_largura, busca_em_profundidade, dijkstra):
            with self.subTest(busca=busca.__name__):
                metricas = calcular_metricas_busca(busca(grafo, "S", "G"), 5)
                self.assertFalse(metricas.sucesso)
                self.assertEqual(metricas.quantidade_visitados, 1)
                self.assertEqual(metricas.quantidade_vertices_caminho, 0)
                self.assertEqual(metricas.quantidade_arestas_caminho, 0)
                self.assertIsNone(metricas.distancia_total)
                self.assertEqual(metricas.tempo_execucao_ns, 5)

    def test_origem_igual_destino(self) -> None:
        for busca in (busca_em_largura, busca_em_profundidade, dijkstra):
            with self.subTest(busca=busca.__name__):
                metricas = calcular_metricas_busca(busca(self.grafo, "S", "S"), 0)
                self.assertEqual(metricas.quantidade_visitados, 1)
                self.assertEqual(metricas.quantidade_vertices_caminho, 1)
                self.assertEqual(metricas.quantidade_arestas_caminho, 0)
                self.assertEqual(metricas.distancia_total, 0.0)

    def test_tempos_invalidos(self) -> None:
        resultado = busca_em_largura(self.grafo, "S", "G")
        for tempo in (True, 1.5, "1"):
            with self.subTest(tempo=tempo), self.assertRaises(TypeError):
                calcular_metricas_busca(resultado, tempo)
        with self.assertRaises(ValueError):
            calcular_metricas_busca(resultado, -1)

    def test_resultado_de_tipo_invalido(self) -> None:
        with self.assertRaises(TypeError):
            calcular_metricas_busca(None, 0)

    def test_contagem_de_visitados_inconsistente(self) -> None:
        resultado = busca_em_largura(self.grafo, "S", "G")
        with self.assertRaises(ValueError):
            calcular_metricas_busca(replace(resultado, quantidade_visitados=1), 0)
        with self.assertRaises(ValueError):
            calcular_metricas_busca(replace(resultado, ordem_visitados=("S", "S")), 0)

    def test_caminho_de_sucesso_inconsistente(self) -> None:
        resultado = busca_em_largura(self.grafo, "S", "G")
        for alteracao in (
            {"quantidade_vertices_caminho": 99},
            {"quantidade_arestas_caminho": 99},
            {"distancia_total": None},
            {"distancia_total": float("inf")},
            {"caminho": ("S", "A")},
        ):
            with self.subTest(alteracao=alteracao), self.assertRaises(ValueError):
                calcular_metricas_busca(replace(resultado, **alteracao), 0)

    def test_falha_inconsistente(self) -> None:
        resultado = busca_em_largura(self.grafo, "S", "G")
        for alteracao in (
            {"sucesso": False},
            {"sucesso": False, "caminho": (), "quantidade_vertices_caminho": 0,
             "quantidade_arestas_caminho": 0, "distancia_total": 0.0},
            {"sucesso": None},
        ):
            with self.subTest(alteracao=alteracao), self.assertRaises(ValueError):
                calcular_metricas_busca(replace(resultado, **alteracao), 0)

    def test_registro_imutavel(self) -> None:
        metricas = calcular_metricas_busca(busca_em_largura(self.grafo, "S", "G"), 1)
        self.assertIsInstance(metricas, MetricasBusca)
        with self.assertRaises(FrozenInstanceError):
            metricas.tempo_execucao_ns = 2


class TestMedicaoTempo(unittest.TestCase):
    def test_conversao_ns_ms(self) -> None:
        self.assertEqual(tempo_ns_para_ms(1_500_000), 1.5)
        self.assertEqual(tempo_ns_para_ms(0), 0.0)

    def test_conversao_rejeita_valores_invalidos(self) -> None:
        for tempo in (True, 1.2, "0"):
            with self.subTest(tempo=tempo), self.assertRaises(TypeError):
                tempo_ns_para_ms(tempo)
        with self.assertRaises(ValueError):
            tempo_ns_para_ms(-1)

    def test_prm_mede_apenas_construcao_e_depois_consolida(self) -> None:
        configuracao = Configuracao(quantidade_obstaculos=0, n=1, k=1)
        mapa = gerar_mapa(configuracao)
        grafo = Grafo()
        eventos = []

        def relogio() -> int:
            eventos.append("relogio")
            return (100, 175)[eventos.count("relogio") - 1]

        def construir(*args) -> Grafo:
            eventos.append("construir")
            self.assertEqual(args, (mapa, configuracao))
            return grafo

        def consolidar(valor: Grafo) -> MetricasGrafo:
            eventos.append("consolidar")
            self.assertIs(valor, grafo)
            return MetricasGrafo(0, 0, 0.0)

        with patch("src.metricas.time.perf_counter_ns", side_effect=relogio) as timer, \
                patch("src.metricas.construir_prm", side_effect=construir), \
                patch("src.metricas.calcular_metricas_grafo", side_effect=consolidar):
            medicao = medir_construcao_prm(mapa, configuracao)
        self.assertEqual(timer.call_count, 2)
        self.assertEqual(eventos, ["relogio", "construir", "relogio", "consolidar"])
        self.assertIs(medicao.grafo, grafo)
        self.assertEqual(medicao.tempo_construcao_ns, 75)

    def test_busca_mede_apenas_execucao_e_depois_consolida(self) -> None:
        grafo = criar_grafo_comparativo()
        resultado = busca_em_largura(grafo, "S", "G")
        eventos = []

        def relogio() -> int:
            eventos.append("relogio")
            return (1_000, 1_025)[eventos.count("relogio") - 1]

        def buscar(*args):
            eventos.append("buscar")
            self.assertIs(args[0], grafo)
            return resultado

        def consolidar(valor, tempo):
            eventos.append("consolidar")
            return calcular_metricas_busca(valor, tempo)

        with patch("src.metricas.time.perf_counter_ns", side_effect=relogio) as timer, \
                patch.dict("src.metricas._BUSCAS", {"bfs": buscar}), \
                patch("src.metricas.calcular_metricas_busca", side_effect=consolidar):
            metricas = medir_busca(grafo, "S", "G", "bfs")
        self.assertEqual(timer.call_count, 2)
        self.assertEqual(eventos, ["relogio", "buscar", "relogio", "consolidar"])
        self.assertIs(metricas.resultado, resultado)
        self.assertEqual(metricas.tempo_execucao_ns, 25)

    def test_identificador_de_busca_invalido_nao_aciona_relogio(self) -> None:
        grafo = criar_grafo_comparativo()
        with patch("src.metricas.time.perf_counter_ns") as timer:
            for algoritmo in ("BFS", "astar", "", None):
                with self.subTest(algoritmo=algoritmo), self.assertRaises(ValueError):
                    medir_busca(grafo, "S", "G", algoritmo)
            timer.assert_not_called()

    def test_relogio_regressivo_e_rejeitado(self) -> None:
        grafo = criar_grafo_comparativo()
        with patch("src.metricas.time.perf_counter_ns", side_effect=[20, 10]):
            with self.assertRaises(ValueError):
                medir_busca(grafo, "S", "G", "bfs")

    def test_relogio_regressivo_no_prm_e_rejeitado(self) -> None:
        configuracao = Configuracao(quantidade_obstaculos=0, n=1, k=1)
        mapa = gerar_mapa(configuracao)
        with patch("src.metricas.time.perf_counter_ns", side_effect=[20, 10]):
            with self.assertRaises(ValueError):
                medir_construcao_prm(mapa, configuracao)

    def test_construcao_e_busca_reais_em_caso_reduzido(self) -> None:
        configuracao = Configuracao(seed=7, quantidade_obstaculos=0, n=3, k=4)
        mapa = gerar_mapa(configuracao)
        medicao = medir_construcao_prm(mapa, configuracao)
        self.assertEqual(medicao.metricas_grafo.quantidade_vertices, 5)
        self.assertGreaterEqual(medicao.tempo_construcao_ns, 0)
        self.assertEqual(medicao.metricas_grafo, calcular_metricas_grafo(medicao.grafo))
        buscas = medir_todas_buscas(medicao.grafo)
        self.assertEqual(tuple(buscas), ("bfs", "dfs", "dijkstra"))
        for metrica in buscas.values():
            self.assertTrue(metrica.sucesso)
            self.assertEqual(metrica.resultado.caminho[0], "S")
            self.assertEqual(metrica.resultado.caminho[-1], "G")
            self.assertGreaterEqual(metrica.tempo_execucao_ns, 0)


class TestComparacao(unittest.TestCase):
    def test_mesmo_grafo_e_diferenca_entre_arestas_e_distancia(self) -> None:
        grafo = criar_grafo_comparativo()
        vertices_antes = grafo.listar_vertices()
        arestas_antes = grafo.listar_arestas()
        vizinhos_antes = {
            v.identificador: dict(grafo.obter_vizinhos(v.identificador))
            for v in vertices_antes
        }
        vistos = []

        def registrar(funcao):
            def busca(grafo_recebido, origem, destino):
                vistos.append(grafo_recebido)
                return funcao(grafo_recebido, origem, destino)
            return busca

        with patch.dict("src.metricas._BUSCAS", {
            "bfs": registrar(busca_em_largura),
            "dfs": registrar(busca_em_profundidade),
            "dijkstra": registrar(dijkstra),
        }):
            resultados = medir_todas_buscas(grafo)
        self.assertEqual(len(vistos), 3)
        self.assertTrue(all(v is grafo for v in vistos))
        self.assertTrue(all(m.sucesso for m in resultados.values()))
        self.assertEqual(resultados["bfs"].quantidade_arestas_caminho, 2)
        self.assertEqual(resultados["dijkstra"].quantidade_arestas_caminho, 3)
        self.assertGreater(
            resultados["bfs"].distancia_total,
            resultados["dijkstra"].distancia_total,
        )
        self.assertEqual(grafo.listar_vertices(), vertices_antes)
        self.assertEqual(grafo.listar_arestas(), arestas_antes)
        self.assertEqual(
            {v.identificador: dict(grafo.obter_vizinhos(v.identificador))
             for v in vertices_antes},
            vizinhos_antes,
        )

    def test_tres_buscas_falham_sem_descartar_metricas(self) -> None:
        grafo = Grafo()
        grafo.adicionar_vertice("S", Ponto(0, 0))
        grafo.adicionar_vertice("G", Ponto(1, 0))
        resultados = medir_todas_buscas(grafo)
        self.assertEqual(len(resultados), 3)
        for metrica in resultados.values():
            self.assertFalse(metrica.sucesso)
            self.assertEqual(metrica.quantidade_visitados, 1)
            self.assertIsNone(metrica.distancia_total)
            self.assertGreaterEqual(metrica.tempo_execucao_ns, 0)

    def test_cada_busca_usa_relogio_separado(self) -> None:
        grafo = criar_grafo_comparativo()
        leituras = [1, 11, 20, 32, 40, 55]
        with patch(
            "src.metricas.time.perf_counter_ns", side_effect=leituras
        ) as timer:
            resultados = medir_todas_buscas(grafo)
        self.assertEqual(timer.call_count, 6)
        self.assertEqual(
            [m.tempo_execucao_ns for m in resultados.values()],
            [10, 12, 15],
        )
