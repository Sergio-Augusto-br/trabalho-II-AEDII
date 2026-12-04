"""Testes determinísticos da estrutura de grafo da Etapa 04."""

import unittest
from dataclasses import FrozenInstanceError
from fractions import Fraction

from src.geometria import Ponto
from src.grafo import Aresta, Grafo, Vertice


class TesteGrafo(unittest.TestCase):
    """Exercita operações e invariantes sem PRM ou experimentos."""

    def setUp(self) -> None:
        self.grafo = Grafo()
        self.grafo.adicionar_vertice("S", Ponto(0, 0))
        self.grafo.adicionar_vertice("G", Ponto(3, 4))
        self.grafo.adicionar_vertice("V1", Ponto(3, 0))
        self.grafo.adicionar_vertice("I", Ponto(8, 8))

    def test_grafo_vazio(self) -> None:
        grafo = Grafo()
        self.assertEqual(grafo.listar_vertices(), ())
        self.assertEqual(grafo.listar_arestas(), ())
        self.assertEqual(grafo.quantidade_vertices(), 0)
        self.assertEqual(grafo.quantidade_arestas(), 0)
        self.assertEqual(grafo.grau_medio(), 0.0)
        self.assertIsNone(grafo.validar_integridade())

    def test_vertices_e_consultas(self) -> None:
        self.assertEqual(self.grafo.quantidade_vertices(), 4)
        self.assertEqual(self.grafo.obter_vertice("S"), Vertice("S", Ponto(0, 0)))
        self.assertTrue(self.grafo.possui_vertice("G"))
        self.assertFalse(self.grafo.possui_vertice("X"))
        self.assertEqual([v.identificador for v in self.grafo.listar_vertices()],
                         ["S", "G", "V1", "I"])
        with self.assertRaises(KeyError):
            self.grafo.obter_vertice("X")

    def test_adicionar_vertice_retorna_registro(self) -> None:
        vertice = self.grafo.adicionar_vertice("V2", Ponto(9, 9))
        self.assertIs(vertice, self.grafo.obter_vertice("V2"))
        self.assertEqual(self.grafo.grau("V2"), 0)

    def test_identificadores_invalidos(self) -> None:
        for identificador, erro in (("", ValueError), (" ", ValueError),
                                    (" S", ValueError), ("G ", ValueError),
                                    (42, TypeError), (None, TypeError)):
            with self.subTest(identificador=identificador):
                with self.assertRaises(erro):
                    self.grafo.adicionar_vertice(identificador, Ponto(9, 9))
        self.assertEqual(self.grafo.quantidade_vertices(), 4)
        self.grafo.validar_integridade()

    def test_identificador_duplicado_preserva_coordenadas(self) -> None:
        with self.assertRaises(ValueError):
            self.grafo.adicionar_vertice("S", Ponto(9, 9))
        self.assertEqual(self.grafo.obter_vertice("S").ponto, Ponto(0, 0))
        self.assertEqual(self.grafo.quantidade_vertices(), 4)

    def test_coordenadas_duplicadas_sao_rejeitadas(self) -> None:
        with self.assertRaises(ValueError):
            self.grafo.adicionar_vertice("V2", Ponto(0.0, -0.0))
        self.assertFalse(self.grafo.possui_vertice("V2"))
        self.grafo.validar_integridade()

    def test_ponto_obrigatorio(self) -> None:
        with self.assertRaises(TypeError):
            self.grafo.adicionar_vertice("V2", (9, 9))
        self.assertFalse(self.grafo.possui_vertice("V2"))

    def test_aresta_reciproca_com_peso_euclidiano(self) -> None:
        self.assertTrue(self.grafo.adicionar_aresta("S", "G"))
        self.assertTrue(self.grafo.possui_aresta("S", "G"))
        self.assertTrue(self.grafo.possui_aresta("G", "S"))
        self.assertEqual(self.grafo.obter_peso("S", "G"), 5.0)
        self.assertEqual(self.grafo.obter_peso("G", "S"), 5.0)
        self.assertEqual(self.grafo.quantidade_arestas(), 1)
        self.assertEqual(self.grafo.listar_arestas(), (Aresta("S", "G", 5.0),))
        self.grafo.validar_integridade()

    def test_registro_de_aresta_invalido(self) -> None:
        for origem, destino, peso, erro in (
            ("S", "S", 1.0, ValueError),
            ("S", "G", 0.0, ValueError),
            ("S", "G", -1.0, ValueError),
            ("S", "G", float("inf"), ValueError),
            ("S", "G", float("nan"), ValueError),
            ("S", "G", True, TypeError),
            ("", "G", 1.0, ValueError),
        ):
            with self.subTest(origem=origem, destino=destino, peso=peso):
                with self.assertRaises(erro):
                    Aresta(origem, destino, peso)

    def test_aresta_duplicada_e_invertida_sao_idempotentes(self) -> None:
        self.grafo.adicionar_aresta("S", "G")
        self.assertFalse(self.grafo.adicionar_aresta("S", "G"))
        self.assertFalse(self.grafo.adicionar_aresta("G", "S"))
        self.assertEqual(self.grafo.quantidade_arestas(), 1)
        self.assertEqual(self.grafo.obter_peso("S", "G"), 5.0)
        self.assertEqual(self.grafo.listar_arestas(), (Aresta("S", "G", 5.0),))

    def test_extremos_ausentes_e_laco_preservam_grafo(self) -> None:
        for origem, destino, erro in (("S", "X", KeyError),
                                      ("X", "G", KeyError),
                                      ("S", "S", ValueError)):
            with self.subTest(origem=origem, destino=destino):
                with self.assertRaises(erro):
                    self.grafo.adicionar_aresta(origem, destino)
        self.assertEqual(self.grafo.quantidade_arestas(), 0)
        self.assertEqual(self.grafo.listar_arestas(), ())
        self.grafo.validar_integridade()

    def test_consulta_de_aresta_ausente(self) -> None:
        self.assertFalse(self.grafo.possui_aresta("S", "G"))
        self.assertFalse(self.grafo.possui_aresta("X", "G"))
        with self.assertRaises(KeyError):
            self.grafo.obter_peso("S", "G")
        with self.assertRaises(KeyError):
            self.grafo.obter_peso("X", "G")

    def test_distancia_que_transborda_e_rejeitada(self) -> None:
        grafo = Grafo()
        grafo.adicionar_vertice("A", Ponto(-1e308, 0))
        grafo.adicionar_vertice("B", Ponto(1e308, 0))
        with self.assertRaises(ValueError):
            grafo.adicionar_aresta("A", "B")
        self.assertEqual(grafo.quantidade_arestas(), 0)
        grafo.validar_integridade()

    def test_distancia_subnormal_positiva_e_aceita(self) -> None:
        grafo = Grafo()
        grafo.adicionar_vertice("A", Ponto(0, 0))
        grafo.adicionar_vertice("B", Ponto(5e-324, 0))
        # A menor distância subnormal positiva é representável pelo hypot.
        self.assertTrue(grafo.adicionar_aresta("A", "B"))
        self.assertGreater(grafo.obter_peso("A", "B"), 0)

    def test_distancia_nao_representavel_como_float_e_rejeitada(self) -> None:
        grafo = Grafo()
        grafo.adicionar_vertice("A", Ponto(0, 0))
        grafo.adicionar_vertice("B", Ponto(Fraction(1, 10**400), 0))
        with self.assertRaises(ValueError):
            grafo.adicionar_aresta("A", "B")
        self.assertEqual(grafo.quantidade_arestas(), 0)
        grafo.validar_integridade()

    def test_graus_e_contagem_unica(self) -> None:
        self.grafo.adicionar_aresta("S", "G")
        self.grafo.adicionar_aresta("S", "V1")
        self.grafo.adicionar_aresta("G", "V1")
        self.assertEqual(self.grafo.quantidade_arestas(), 3)
        self.assertEqual([self.grafo.grau(v.identificador)
                          for v in self.grafo.listar_vertices()], [2, 2, 2, 0])
        self.assertEqual(self.grafo.grau_medio(), 1.5)
        self.assertEqual(sum(self.grafo.grau(v.identificador)
                             for v in self.grafo.listar_vertices()),
                         2 * self.grafo.quantidade_arestas())
        with self.assertRaises(KeyError):
            self.grafo.grau("X")
        self.grafo.validar_integridade()

    def test_grafo_desconectado_e_isolado_sao_validos(self) -> None:
        self.grafo.adicionar_aresta("S", "V1")
        self.assertEqual(self.grafo.grau("I"), 0)
        self.assertEqual(self.grafo.grau("G"), 0)
        self.assertEqual(self.grafo.grau_medio(), 0.5)
        self.grafo.validar_integridade()

    def test_ordem_de_vertices_vizinhos_e_arestas(self) -> None:
        self.grafo.adicionar_aresta("G", "V1")
        self.grafo.adicionar_aresta("S", "V1")
        self.grafo.adicionar_aresta("S", "G")
        self.assertEqual(list(self.grafo.obter_vizinhos("S")), ["V1", "G"])
        self.assertEqual(list(self.grafo.obter_vizinhos("G")), ["V1", "S"])
        self.assertEqual(self.grafo.listar_arestas(), (
            Aresta("S", "V1", 3.0),
            Aresta("S", "G", 5.0),
            Aresta("G", "V1", 4.0),
        ))
        self.assertEqual(self.grafo.listar_arestas(), self.grafo.listar_arestas())

    def test_consultas_nao_permitam_mutacao(self) -> None:
        self.grafo.adicionar_aresta("S", "G")
        vertice = self.grafo.obter_vertice("S")
        aresta = self.grafo.listar_arestas()[0]
        with self.assertRaises(FrozenInstanceError):
            vertice.ponto = Ponto(9, 9)
        with self.assertRaises(FrozenInstanceError):
            aresta.peso = 99
        with self.assertRaises(TypeError):
            self.grafo.obter_vizinhos("S")["G"] = 99
        with self.assertRaises(AttributeError):
            self.grafo.listar_vertices().append(Vertice("X", Ponto(9, 9)))
        with self.assertRaises(AttributeError):
            self.grafo.listar_arestas().append(Aresta("S", "G", 99))
        self.assertEqual(self.grafo.obter_peso("G", "S"), 5.0)
        self.assertEqual(self.grafo.quantidade_arestas(), 1)
        self.grafo.validar_integridade()

    def test_visao_de_vizinhos_e_viva(self) -> None:
        vizinhos = self.grafo.obter_vizinhos("S")
        self.assertEqual(list(vizinhos), [])
        self.grafo.adicionar_aresta("S", "G")
        self.assertEqual(list(vizinhos.items()), [("G", 5.0)])
        with self.assertRaises(KeyError):
            self.grafo.obter_vizinhos("X")

    def test_integridade_detecta_corrupcao_controlada(self) -> None:
        alteracoes = (
            lambda g: g._adjacencias["G"].pop("S"),
            lambda g: g._adjacencias["G"].__setitem__("S", 4.0),
            lambda g: g._adjacencias["S"].__setitem__("G", 4.0),
            lambda g: g._adjacencias["S"].__setitem__("S", 1.0),
            lambda g: g._adjacencias["S"].__setitem__("X", 1.0),
            lambda g: g._adjacencias.__setitem__("X", {}),
            lambda g: setattr(g, "_quantidade_arestas", 2),
            lambda g: g._coordenadas.pop(Ponto(0, 0)),
            lambda g: g._coordenadas.__setitem__(Ponto(0, 0), "G"),
        )
        for indice, alterar in enumerate(alteracoes):
            with self.subTest(alteracao=indice):
                grafo = Grafo()
                grafo.adicionar_vertice("S", Ponto(0, 0))
                grafo.adicionar_vertice("G", Ponto(3, 4))
                grafo.adicionar_aresta("S", "G")
                alterar(grafo)
                with self.assertRaises(ValueError):
                    grafo.validar_integridade()


if __name__ == "__main__":
    unittest.main()
