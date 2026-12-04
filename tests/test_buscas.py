"""Testes determinísticos de BFS, DFS e Dijkstra no mesmo grafo."""

import unittest
from dataclasses import FrozenInstanceError
from math import sqrt
from unittest.mock import patch

from src.buscas import (
    _reconstruir_caminho,
    busca_em_largura,
    busca_em_profundidade,
    dijkstra,
)
from src.configuracao import Configuracao
from src.fronteiras import FronteiraPrioridade
from src.geometria import Ponto, Retangulo, segmento_livre
from src.grafo import Grafo
from src.mapa import Mapa
from src.prm import construir_prm, validar_prm


BUSCAS = (busca_em_largura, busca_em_profundidade, dijkstra)


def _grafo_com_rotas_distintas() -> Grafo:
    """Monta uma rota curta em arestas e outra curta em distância."""
    grafo = Grafo()
    for identificador, ponto in (
        ("S", Ponto(0, 0)),
        ("A", Ponto(0, 10)),
        ("B", Ponto(3, 0)),
        ("C", Ponto(7, 0)),
        ("G", Ponto(10, 0)),
    ):
        grafo.adicionar_vertice(identificador, ponto)
    # B é o primeiro vizinho de S. DFS aprofunda B; BFS descobre G por A.
    for origem, destino in (
        ("S", "B"), ("S", "A"), ("B", "C"),
        ("C", "G"), ("A", "G"),
    ):
        grafo.adicionar_aresta(origem, destino)
    return grafo


def _grafo_relaxamento() -> Grafo:
    """A primeira estimativa de V é pior que a posterior via B."""
    grafo = Grafo()
    for identificador, ponto in (
        ("S", Ponto(0, 0)),
        ("A", Ponto(1, 0)),
        ("B", Ponto(0, 2)),
        ("V", Ponto(0, 3)),
        ("G", Ponto(10, 10)),
    ):
        grafo.adicionar_vertice(identificador, ponto)
    for origem, destino in (
        ("S", "A"), ("S", "B"), ("A", "V"),
        ("B", "V"), ("V", "G"),
    ):
        grafo.adicionar_aresta(origem, destino)
    return grafo


def _conferir_caminho(grafo: Grafo, caminho: tuple[str, ...]) -> None:
    """Confere que cada salto pertence ao grafo e soma seus pesos."""
    for origem, destino in zip(caminho, caminho[1:]):
        if not grafo.possui_aresta(origem, destino):
            raise AssertionError(f"Aresta ausente: {origem}-{destino}")


class TesteContratoComum(unittest.TestCase):
    """Verifica casos compartilhados e ausência de efeitos no grafo."""

    def test_caminho_direto_e_resultado_imutavel(self) -> None:
        grafo = Grafo()
        grafo.adicionar_vertice("S", Ponto(0, 0))
        grafo.adicionar_vertice("G", Ponto(3, 4))
        grafo.adicionar_aresta("S", "G")
        for busca in BUSCAS:
            with self.subTest(busca=busca.__name__):
                resultado = busca(grafo, "S", "G")
                self.assertTrue(resultado.sucesso)
                self.assertEqual(resultado.origem, "S")
                self.assertEqual(resultado.destino, "G")
                self.assertEqual(resultado.caminho, ("S", "G"))
                self.assertEqual(resultado.ordem_visitados, ("S", "G"))
                self.assertEqual(resultado.quantidade_visitados, 2)
                self.assertEqual(resultado.quantidade_vertices_caminho, 2)
                self.assertEqual(resultado.quantidade_arestas_caminho, 1)
                self.assertEqual(resultado.distancia_total, 5.0)
                with self.assertRaises(FrozenInstanceError):
                    resultado.sucesso = False

    def test_origem_igual_ao_destino(self) -> None:
        grafo = _grafo_com_rotas_distintas()
        for busca in BUSCAS:
            with self.subTest(busca=busca.__name__):
                resultado = busca(grafo, "A", "A")
                self.assertEqual(resultado.caminho, ("A",))
                self.assertEqual(resultado.ordem_visitados, ("A",))
                self.assertEqual(resultado.quantidade_visitados, 1)
                self.assertEqual(resultado.quantidade_vertices_caminho, 1)
                self.assertEqual(resultado.quantidade_arestas_caminho, 0)
                self.assertEqual(resultado.distancia_total, 0.0)

    def test_destino_desconectado_e_vertice_isolado(self) -> None:
        grafo = Grafo()
        for identificador, ponto in (
            ("S", Ponto(0, 0)), ("A", Ponto(1, 0)),
            ("G", Ponto(10, 0)), ("I", Ponto(20, 0)),
        ):
            grafo.adicionar_vertice(identificador, ponto)
        grafo.adicionar_aresta("S", "A")
        for busca in BUSCAS:
            with self.subTest(busca=busca.__name__):
                resultado = busca(grafo, "S", "G")
                self.assertFalse(resultado.sucesso)
                self.assertEqual(resultado.ordem_visitados, ("S", "A"))
                self.assertEqual(resultado.quantidade_visitados, 2)
                self.assertEqual(resultado.caminho, ())
                self.assertEqual(resultado.quantidade_vertices_caminho, 0)
                self.assertEqual(resultado.quantidade_arestas_caminho, 0)
                self.assertIsNone(resultado.distancia_total)
                isolado = busca(grafo, "I", "G")
                self.assertEqual(isolado.ordem_visitados, ("I",))
                self.assertIsNone(isolado.distancia_total)

    def test_identificador_inexistente(self) -> None:
        grafo = _grafo_com_rotas_distintas()
        for busca in BUSCAS:
            with self.subTest(busca=busca.__name__):
                with self.assertRaisesRegex(KeyError, "origem.*não existe"):
                    busca(grafo, "X", "G")
                with self.assertRaisesRegex(KeyError, "destino.*não existe"):
                    busca(grafo, "S", "X")

    def test_reconstrucao_rejeita_ciclo_e_lacuna(self) -> None:
        with self.assertRaisesRegex(ValueError, "ciclo"):
            _reconstruir_caminho({"S": None, "A": "B", "B": "A"}, "S", "A")
        with self.assertRaisesRegex(ValueError, "não alcança"):
            _reconstruir_caminho({"S": None, "A": None}, "S", "A")

    def test_resultados_independentes_e_grafo_preservado(self) -> None:
        grafo = _grafo_com_rotas_distintas()
        antes_vertices = grafo.listar_vertices()
        antes_arestas = grafo.listar_arestas()
        antes_vizinhos = {
            vertice.identificador: tuple(
                grafo.obter_vizinhos(vertice.identificador).items()
            ) for vertice in antes_vertices
        }
        primeira_ordem = [busca(grafo, "S", "G") for busca in BUSCAS]
        segunda_ordem = [busca(grafo, "S", "G") for busca in reversed(BUSCAS)]
        for resultado in primeira_ordem + segunda_ordem:
            self.assertTrue(resultado.sucesso)
            _conferir_caminho(grafo, resultado.caminho)
        for resultado in primeira_ordem:
            self.assertEqual(resultado, next(
                outro for outro in segunda_ordem
                if outro.algoritmo == resultado.algoritmo
            ))
        self.assertEqual(grafo.listar_vertices(), antes_vertices)
        self.assertEqual(grafo.listar_arestas(), antes_arestas)
        self.assertEqual({
            vertice.identificador: tuple(
                grafo.obter_vizinhos(vertice.identificador).items()
            ) for vertice in grafo.listar_vertices()
        }, antes_vizinhos)
        grafo.validar_integridade()


class TesteBFSDFS(unittest.TestCase):
    """Compara número de arestas e ordem de exploração."""

    def test_bfs_minimiza_arestas_mas_nao_distancia(self) -> None:
        grafo = _grafo_com_rotas_distintas()
        resultado = busca_em_largura(grafo, "S", "G")
        self.assertEqual(resultado.algoritmo, "BFS")
        self.assertEqual(resultado.ordem_visitados,
                         ("S", "B", "A", "C", "G"))
        self.assertEqual(resultado.caminho, ("S", "A", "G"))
        self.assertEqual(resultado.quantidade_arestas_caminho, 2)
        self.assertAlmostEqual(resultado.distancia_total, 10 + sqrt(200))
        self.assertGreater(resultado.distancia_total, 10.0)

    def test_dfs_aprofunda_primeiro_vizinho_e_difere_da_bfs(self) -> None:
        grafo = _grafo_com_rotas_distintas()
        resultado = busca_em_profundidade(grafo, "S", "G")
        self.assertEqual(resultado.algoritmo, "DFS")
        self.assertEqual(resultado.ordem_visitados, ("S", "B", "C", "G"))
        self.assertEqual(resultado.caminho, ("S", "B", "C", "G"))
        self.assertEqual(resultado.quantidade_arestas_caminho, 3)
        self.assertEqual(resultado.distancia_total, 10.0)
        self.assertNotEqual(resultado.caminho,
                            busca_em_largura(grafo, "S", "G").caminho)

    def test_dfs_com_ciclo_nao_repete_visitados(self) -> None:
        grafo = _grafo_com_rotas_distintas()
        grafo.adicionar_aresta("B", "A")
        resultado = busca_em_profundidade(grafo, "S", "G")
        self.assertTrue(resultado.sucesso)
        self.assertEqual(len(resultado.ordem_visitados),
                         len(set(resultado.ordem_visitados)))
        _conferir_caminho(grafo, resultado.caminho)


class FronteiraObservada(FronteiraPrioridade):
    """Registra remoções para verificar o descarte de entradas obsoletas."""

    removidos: list[tuple[float, str]] = []

    def remover(self) -> tuple[float, str]:
        """Retira uma entrada e registra a remoção."""
        entrada = super().remover()
        self.removidos.append(entrada)
        return entrada


class TesteDijkstra(unittest.TestCase):
    """Confere custos, relaxamento, desempate e entradas obsoletas."""

    def test_menor_distancia_mesmo_com_mais_arestas(self) -> None:
        grafo = _grafo_com_rotas_distintas()
        resultado = dijkstra(grafo, "S", "G")
        self.assertEqual(resultado.algoritmo, "Dijkstra")
        self.assertEqual(resultado.caminho, ("S", "B", "C", "G"))
        self.assertEqual(resultado.quantidade_arestas_caminho, 3)
        self.assertEqual(resultado.distancia_total, 10.0)
        self.assertEqual(resultado.ordem_visitados,
                         ("S", "B", "C", "A", "G"))
        self.assertLess(resultado.distancia_total,
                        busca_em_largura(grafo, "S", "G").distancia_total)

    def test_relaxamento_atualiza_predecessor_e_descarta_obsoleto(self) -> None:
        grafo = _grafo_relaxamento()
        FronteiraObservada.removidos = []
        with patch("src.buscas.FronteiraPrioridade", FronteiraObservada):
            resultado = dijkstra(grafo, "S", "G")
        self.assertEqual(resultado.caminho, ("S", "B", "V", "G"))
        self.assertAlmostEqual(resultado.distancia_total, 3 + sqrt(149))
        self.assertEqual(resultado.ordem_visitados,
                         ("S", "A", "B", "V", "G"))
        self.assertEqual(
            [id_ for _, id_ in FronteiraObservada.removidos].count("V"), 2
        )
        self.assertEqual(resultado.quantidade_visitados, 5)

    def test_empate_preserva_primeiro_predecessor(self) -> None:
        grafo = Grafo()
        for identificador, ponto in (
            ("S", Ponto(0, 0)), ("A", Ponto(1, 0)),
            ("B", Ponto(0, 1)), ("G", Ponto(1, 1)),
        ):
            grafo.adicionar_vertice(identificador, ponto)
        for origem, destino in (
            ("S", "A"), ("S", "B"), ("A", "G"), ("B", "G")
        ):
            grafo.adicionar_aresta(origem, destino)
        resultado = dijkstra(grafo, "S", "G")
        self.assertEqual(resultado.ordem_visitados,
                         ("S", "A", "B", "G"))
        self.assertEqual(resultado.caminho, ("S", "A", "G"))
        self.assertEqual(resultado.distancia_total, 2.0)


class TesteIntegracaoPRM(unittest.TestCase):
    """Usa apenas PRMs pequenos de desenvolvimento."""

    def test_prm_livre_compartilhado_pelas_tres_buscas(self) -> None:
        configuracao = Configuracao(
            seed=7, quantidade_obstaculos=0, n=3, k=4,
        )
        mapa = Mapa(100, 100, 7, configuracao.origem,
                    configuracao.destino, ())
        grafo = construir_prm(mapa, configuracao)
        antes = grafo.listar_arestas()
        for busca in BUSCAS:
            with self.subTest(busca=busca.__name__):
                resultado = busca(grafo, "S", "G")
                self.assertTrue(resultado.sucesso)
                self.assertEqual(resultado.caminho[0], "S")
                self.assertEqual(resultado.caminho[-1], "G")
                _conferir_caminho(grafo, resultado.caminho)
                for origem, destino in zip(
                    resultado.caminho, resultado.caminho[1:]
                ):
                    self.assertTrue(segmento_livre(
                        grafo.obter_vertice(origem).ponto,
                        grafo.obter_vertice(destino).ponto,
                        mapa.obstaculos, mapa.largura, mapa.altura,
                    ))
        self.assertEqual(grafo.listar_arestas(), antes)
        validar_prm(grafo, mapa, configuracao)

    def test_prm_desconectado_resulta_em_falha_sem_mudar_grafo(self) -> None:
        configuracao = Configuracao(
            seed=101, quantidade_obstaculos=1, n=1, k=1,
            origem=Ponto(5, 50), destino=Ponto(95, 50),
        )
        mapa = Mapa(100, 100, 101, configuracao.origem,
                    configuracao.destino, (Retangulo(45, 45, 10, 10),))
        with patch("src.prm.gerar_amostras", return_value=(Ponto(30, 50),)):
            grafo = construir_prm(mapa, configuracao)
        antes = grafo.listar_arestas()
        for busca in BUSCAS:
            with self.subTest(busca=busca.__name__):
                resultado = busca(grafo, "S", "G")
                self.assertFalse(resultado.sucesso)
                self.assertEqual(resultado.caminho, ())
                self.assertIsNone(resultado.distancia_total)
        self.assertEqual(grafo.listar_arestas(), antes)
        validar_prm(grafo, mapa, configuracao)


if __name__ == "__main__":
    unittest.main()
