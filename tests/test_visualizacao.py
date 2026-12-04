"""Verifica artistas e dados visuais com o backend não interativo Agg."""

import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import matplotlib

matplotlib.use("Agg")

from matplotlib import pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.collections import LineCollection
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

from src.buscas import busca_em_largura, busca_em_profundidade, dijkstra
from src.configuracao import Configuracao
from src.geometria import Ponto, Retangulo
from src.grafo import Grafo
from src.mapa import Mapa, gerar_mapa
from src.metricas import calcular_metricas_busca, medir_todas_buscas
from src.prm import construir_prm
from src.visualizacao import (
    CORES,
    animar_busca,
    atualizar_quadro_exploracao,
    visualizar_busca,
    visualizar_comparacao,
    visualizar_mapa,
    visualizar_prm,
)


def construir_caso_visual() -> tuple[Mapa, Grafo]:
    """Mapa retangular e grafo com duas rotas e um vértice isolado."""
    mapa = Mapa(
        120, 80, 7, Ponto(0, 0), Ponto(10, 0),
        (Retangulo(30, 40, 12, 8),),
    )
    grafo = Grafo()
    for identificador, ponto in (
        ("S", mapa.origem), ("A", Ponto(0, 10)),
        ("B", Ponto(3, 0)), ("C", Ponto(7, 0)),
        ("G", mapa.destino), ("I", Ponto(90, 10)),
    ):
        grafo.adicionar_vertice(identificador, ponto)
    for origem, destino in (
        ("S", "B"), ("S", "A"), ("B", "C"),
        ("C", "G"), ("A", "G"),
    ):
        grafo.adicionar_aresta(origem, destino)
    return mapa, grafo


def artista_gid(eixos, gid):
    """Localiza artistas públicos por um identificador atribuído pelo módulo."""
    artistas = [
        artista for artista in (*eixos.collections, *eixos.lines, *eixos.texts)
        if artista.get_gid() == gid
    ]
    if len(artistas) != 1:
        raise AssertionError(f"Esperado um artista {gid}, encontrados {len(artistas)}")
    return artistas[0]


class TestVisualizacaoMapa(unittest.TestCase):
    def tearDown(self) -> None:
        plt.close("all")

    def test_mapa_usa_dimensoes_reais_obstaculo_e_marcadores(self) -> None:
        mapa, _ = construir_caso_visual()
        figura = visualizar_mapa(mapa)
        self.assertIsInstance(figura, Figure)
        eixos = figura.axes[0]
        self.assertEqual(eixos.get_xlim(), (0.0, 120.0))
        self.assertEqual(eixos.get_ylim(), (0.0, 80.0))
        self.assertEqual(eixos.get_aspect(), 1.0)
        self.assertEqual((eixos.get_xlabel()[0], eixos.get_ylabel()[0]), ("X", "Y"))
        self.assertIn("seed 7", eixos.get_title())
        self.assertEqual(len(eixos.patches), 1)
        obstaculo = eixos.patches[0]
        self.assertIsInstance(obstaculo, Rectangle)
        self.assertEqual(obstaculo.get_xy(), (30, 40))
        self.assertEqual((obstaculo.get_width(), obstaculo.get_height()), (12, 8))
        self.assertEqual(len(eixos.collections), 2)
        self.assertEqual(tuple(eixos.collections[0].get_offsets()[0]), (0, 0))
        self.assertEqual(tuple(eixos.collections[1].get_offsets()[0]), (10, 0))
        self.assertIsNotNone(eixos.get_legend())
        self.assertEqual(mapa.obstaculos, (Retangulo(30, 40, 12, 8),))

    def test_mapa_sem_obstaculos_e_tamanho_customizado(self) -> None:
        mapa, _ = construir_caso_visual()
        mapa_livre = Mapa(120, 80, 7, mapa.origem, mapa.destino, ())
        figura = visualizar_mapa(
            mapa_livre, tamanho_figura=(9, 5), mostrar_informacoes=False
        )
        self.assertEqual(tuple(figura.get_size_inches()), (9, 5))
        self.assertEqual(len(figura.axes[0].patches), 0)
        self.assertNotIn("seed", figura.axes[0].get_title())

    def test_tamanho_invalido(self) -> None:
        mapa, _ = construir_caso_visual()
        for tamanho in ((0, 5), (5, -1), (5, float("inf")), (True, 5)):
            with self.subTest(tamanho=tamanho), self.assertRaises(ValueError):
                visualizar_mapa(mapa, tamanho_figura=tamanho)


class TestVisualizacaoPRM(unittest.TestCase):
    def tearDown(self) -> None:
        plt.close("all")

    def test_prm_desenha_apenas_arestas_reais_uma_vez(self) -> None:
        mapa, grafo = construir_caso_visual()
        vertices_antes = grafo.listar_vertices()
        arestas_antes = grafo.listar_arestas()
        figura = visualizar_prm(mapa, grafo)
        eixos = figura.axes[0]
        linhas = artista_gid(eixos, "arestas_prm")
        self.assertIsInstance(linhas, LineCollection)
        segmentos = linhas.get_segments()
        self.assertEqual(len(segmentos), grafo.quantidade_arestas())
        esperados = {
            frozenset((
                (grafo.obter_vertice(a.origem).ponto.x,
                 grafo.obter_vertice(a.origem).ponto.y),
                (grafo.obter_vertice(a.destino).ponto.x,
                 grafo.obter_vertice(a.destino).ponto.y),
            ))
            for a in grafo.listar_arestas()
        }
        desenhados = {
            frozenset(tuple(ponto) for ponto in segmento)
            for segmento in segmentos
        }
        self.assertEqual(desenhados, esperados)
        self.assertEqual(len(desenhados), len(segmentos))
        self.assertEqual(len(artista_gid(eixos, "vertices_prm").get_offsets()), 4)
        self.assertIn("V = 6", eixos.texts[0].get_text())
        self.assertIn("E = 5", eixos.texts[0].get_text())
        self.assertIn("Grau médio", eixos.texts[0].get_text())
        self.assertEqual(grafo.listar_vertices(), vertices_antes)
        self.assertEqual(grafo.listar_arestas(), arestas_antes)

    def test_isolado_desconectado_sem_arestas_e_controles(self) -> None:
        mapa, grafo = construir_caso_visual()
        figura = visualizar_prm(
            mapa, grafo, mostrar_arestas=False,
            mostrar_identificadores=True, mostrar_informacoes=False,
        )
        eixos = figura.axes[0]
        self.assertFalse(any(isinstance(c, LineCollection) for c in eixos.collections))
        self.assertIn("I", [texto.get_text() for texto in eixos.texts])
        self.assertEqual(len(artista_gid(eixos, "vertices_prm").get_offsets()), 4)
        grafo_sem_arestas = Grafo()
        grafo_sem_arestas.adicionar_vertice("S", mapa.origem)
        grafo_sem_arestas.adicionar_vertice("G", mapa.destino)
        grafo_sem_arestas.adicionar_vertice("I", Ponto(90, 10))
        outra = visualizar_prm(mapa, grafo_sem_arestas)
        self.assertEqual(
            len(artista_gid(outra.axes[0], "arestas_prm").get_segments()), 0
        )
        self.assertEqual(
            len(artista_gid(outra.axes[0], "vertices_prm").get_offsets()), 1
        )

    def test_configuracao_reduzida_exibe_n_k_sem_deduzir(self) -> None:
        configuracao = Configuracao(seed=7, quantidade_obstaculos=0, n=3, k=4)
        mapa = gerar_mapa(configuracao)
        grafo = construir_prm(mapa, configuracao)
        figura = visualizar_prm(mapa, grafo, configuracao=configuracao)
        texto = figura.axes[0].texts[0].get_text()
        self.assertIn("N = 3", texto)
        self.assertIn("K = 4", texto)
        with self.assertRaises(ValueError):
            visualizar_prm(
                mapa, grafo,
                configuracao=Configuracao(seed=8, quantidade_obstaculos=0, n=3, k=4),
            )

    def test_mapa_e_grafo_incoerentes_sao_rejeitados(self) -> None:
        mapa, grafo = construir_caso_visual()
        outro = Mapa(120, 80, 7, Ponto(1, 1), mapa.destino, mapa.obstaculos)
        with self.assertRaises(ValueError):
            visualizar_prm(outro, grafo)


class TestVisualizacaoBusca(unittest.TestCase):
    def tearDown(self) -> None:
        plt.close("all")

    def test_bfs_dfs_dijkstra_cores_e_caminho_registrado(self) -> None:
        mapa, grafo = construir_caso_visual()
        for busca in (busca_em_largura, busca_em_profundidade, dijkstra):
            with self.subTest(busca=busca.__name__):
                resultado = busca(grafo, "S", "G")
                metrica = calcular_metricas_busca(resultado, 1_500_000)
                figura = visualizar_busca(mapa, grafo, resultado, metrica)
                eixos = figura.axes[0]
                caminho = artista_gid(eixos, "caminho_busca")
                self.assertEqual(caminho.get_color(), CORES[resultado.algoritmo])
                self.assertEqual(
                    list(zip(caminho.get_xdata(), caminho.get_ydata())),
                    [(grafo.obter_vertice(i).ponto.x,
                      grafo.obter_vertice(i).ponto.y)
                     for i in resultado.caminho],
                )
                self.assertEqual(
                    len(artista_gid(eixos, "vertices_visitados").get_offsets()),
                    resultado.quantidade_visitados,
                )
                self.assertIn("1.500 ms", eixos.texts[0].get_text())
                self.assertIn("caminho encontrado", eixos.get_title())
                self.assertIs(metrica.resultado, resultado)

    def test_sem_solucao_mostra_visitados_e_distancia_indisponivel(self) -> None:
        mapa, grafo = construir_caso_visual()
        grafo_sem_caminho = Grafo()
        for identificador in ("S", "G"):
            grafo_sem_caminho.adicionar_vertice(
                identificador, grafo.obter_vertice(identificador).ponto
            )
        resultado = busca_em_largura(grafo_sem_caminho, "S", "G")
        figura = visualizar_busca(mapa, grafo_sem_caminho, resultado)
        eixos = figura.axes[0]
        self.assertIn("sem caminho", eixos.get_title())
        self.assertIn("indisponível", eixos.texts[0].get_text())
        self.assertNotIn("Tempo:", eixos.texts[0].get_text())
        self.assertEqual(len(artista_gid(eixos, "vertices_visitados").get_offsets()), 1)
        self.assertFalse(any(
            linha.get_gid() == "caminho_busca" for linha in eixos.lines
        ))
        self.assertIsNone(resultado.distancia_total)

    def test_origem_igual_destino_e_opcoes(self) -> None:
        mapa, grafo = construir_caso_visual()
        resultado = busca_em_largura(grafo, "S", "S")
        figura = visualizar_busca(
            mapa, grafo, resultado, mostrar_arestas=False,
            mostrar_visitados=False, mostrar_identificadores=True,
            mostrar_informacoes=False,
        )
        eixos = figura.axes[0]
        self.assertEqual(len(artista_gid(eixos, "caminho_busca").get_xdata()), 1)
        self.assertFalse(any(
            c.get_gid() == "vertices_visitados" for c in eixos.collections
        ))
        self.assertFalse(any(c.get_gid() == "arestas_prm" for c in eixos.collections))
        self.assertIn("S", [texto.get_text() for texto in eixos.texts])

    def test_resultado_com_conexao_inexistente_rejeitado(self) -> None:
        mapa, grafo = construir_caso_visual()
        original = busca_em_largura(grafo, "S", "G")
        falso = replace(original, caminho=("S", "I", "G"))
        with self.assertRaises(ValueError):
            visualizar_busca(mapa, grafo, falso)

    def test_metricas_de_outro_resultado_rejeitadas(self) -> None:
        mapa, grafo = construir_caso_visual()
        bfs = busca_em_largura(grafo, "S", "G")
        dfs = busca_em_profundidade(grafo, "S", "G")
        with self.assertRaises(ValueError):
            visualizar_busca(
                mapa, grafo, bfs, calcular_metricas_busca(dfs, 10)
            )


class TestComparacaoVisual(unittest.TestCase):
    def tearDown(self) -> None:
        plt.close("all")

    def test_tres_paineis_mesma_escala_grafo_e_resultados(self) -> None:
        mapa, grafo = construir_caso_visual()
        antes = grafo.listar_arestas()
        resultados = {
            "bfs": busca_em_largura(grafo, "S", "G"),
            "dfs": busca_em_profundidade(grafo, "S", "G"),
            "dijkstra": dijkstra(grafo, "S", "G"),
        }
        with patch("src.prm.construir_prm") as reconstruir, \
                patch("src.buscas.busca_em_largura") as buscar:
            figura = visualizar_comparacao(mapa, grafo, resultados)
            reconstruir.assert_not_called()
            buscar.assert_not_called()
        self.assertEqual(len(figura.axes), 3)
        self.assertIn("seed 7", figura.texts[0].get_text())
        for eixos, (chave, resultado) in zip(figura.axes, resultados.items()):
            self.assertIn(resultado.algoritmo, eixos.get_title())
            self.assertEqual(eixos.get_xlim(), (0.0, 120.0))
            self.assertEqual(eixos.get_ylim(), (0.0, 80.0))
            self.assertEqual(eixos.get_aspect(), 1.0)
            self.assertEqual(len(artista_gid(eixos, "arestas_prm").get_segments()), 5)
            self.assertEqual(
                len(artista_gid(eixos, "caminho_busca").get_xdata()),
                resultado.quantidade_vertices_caminho,
            )
            self.assertIn("Visitados:", eixos.texts[0].get_text())
        self.assertEqual(grafo.listar_arestas(), antes)

    def test_comparacao_aceita_metricas_e_falhas(self) -> None:
        mapa, grafo = construir_caso_visual()
        metricas = medir_todas_buscas(grafo)
        figura = visualizar_comparacao(mapa, grafo, metricas)
        for eixos in figura.axes:
            self.assertIn("Tempo:", eixos.texts[0].get_text())
        grafo_sem_caminho = Grafo()
        grafo_sem_caminho.adicionar_vertice("S", mapa.origem)
        grafo_sem_caminho.adicionar_vertice("G", mapa.destino)
        falhas = medir_todas_buscas(grafo_sem_caminho)
        outra = visualizar_comparacao(mapa, grafo_sem_caminho, falhas)
        self.assertTrue(all("sem caminho" in a.get_title() for a in outra.axes))
        self.assertTrue(all(not a.lines for a in outra.axes))

    def test_resultado_ausente_ou_trocado_rejeitado(self) -> None:
        mapa, grafo = construir_caso_visual()
        bfs = busca_em_largura(grafo, "S", "G")
        with self.assertRaises(ValueError):
            visualizar_comparacao(mapa, grafo, {"bfs": bfs})
        with self.assertRaises(ValueError):
            visualizar_comparacao(
                mapa, grafo, {"bfs": bfs, "dfs": bfs, "dijkstra": bfs}
            )


class TestAnimacaoVisual(unittest.TestCase):
    def tearDown(self) -> None:
        plt.close("all")

    def test_animacao_retorna_funcanimation_e_intervalo(self) -> None:
        mapa, grafo = construir_caso_visual()
        resultado = busca_em_largura(grafo, "S", "G")
        with patch("src.prm.construir_prm") as reconstruir, \
                patch("src.buscas.busca_em_largura") as buscar:
            animacao = animar_busca(mapa, grafo, resultado, intervalo_ms=75)
            reconstruir.assert_not_called()
            buscar.assert_not_called()
        self.assertIsInstance(animacao, FuncAnimation)
        self.assertIsInstance(animacao.figura, Figure)
        self.assertEqual(animacao.event_source.interval, 75)
        animacao.figura.canvas.draw()

    def test_progressao_por_quadro_e_caminho_apenas_no_final(self) -> None:
        mapa, grafo = construir_caso_visual()
        resultado = busca_em_largura(grafo, "S", "G")
        animacao = animar_busca(mapa, grafo, resultado)
        eixos = animacao.figura.axes[0]
        visitados = artista_gid(eixos, "animacao_visitados")
        atual = artista_gid(eixos, "animacao_atual")
        caminho = artista_gid(eixos, "animacao_caminho")
        contador = artista_gid(eixos, "animacao_contador")
        self.assertEqual(len(visitados.get_offsets()), 0)
        atualizar_quadro_exploracao(
            1, grafo, resultado, visitados, atual, caminho, contador
        )
        self.assertEqual(tuple(visitados.get_offsets()[0]), (0, 0))
        self.assertEqual(tuple(atual.get_offsets()[0]), (0, 0))
        self.assertFalse(caminho.get_visible())
        self.assertIn("1/", contador.get_text())
        self.assertIn("atual: S", contador.get_text())
        fim = len(resultado.ordem_visitados) + 1
        atualizar_quadro_exploracao(
            fim, grafo, resultado, visitados, atual, caminho, contador
        )
        self.assertEqual(len(visitados.get_offsets()), resultado.quantidade_visitados)
        self.assertFalse(atual.get_visible())
        self.assertTrue(caminho.get_visible())
        self.assertEqual(
            len(caminho.get_xdata()), resultado.quantidade_vertices_caminho
        )
        self.assertIn("caminho encontrado", contador.get_text())
        animacao.figura.canvas.draw()

    def test_animacao_sem_solucao_nao_desenha_caminho(self) -> None:
        mapa, _ = construir_caso_visual()
        grafo = Grafo()
        grafo.adicionar_vertice("S", mapa.origem)
        grafo.adicionar_vertice("G", mapa.destino)
        resultado = busca_em_largura(grafo, "S", "G")
        animacao = animar_busca(mapa, grafo, resultado)
        eixos = animacao.figura.axes[0]
        artistas = [artista_gid(eixos, gid) for gid in (
            "animacao_visitados", "animacao_atual",
            "animacao_caminho", "animacao_contador"
        )]
        atualizar_quadro_exploracao(
            len(resultado.ordem_visitados) + 1, grafo, resultado, *artistas
        )
        self.assertFalse(artistas[2].get_visible())
        self.assertIn("nenhum caminho encontrado", artistas[3].get_text())
        animacao.figura.canvas.draw()

    def test_intervalo_e_quadro_invalidos(self) -> None:
        mapa, grafo = construir_caso_visual()
        resultado = busca_em_largura(grafo, "S", "G")
        for intervalo in (0, -1, 1.5, True):
            with self.subTest(intervalo=intervalo), self.assertRaises(ValueError):
                animar_busca(mapa, grafo, resultado, intervalo_ms=intervalo)
        animacao = animar_busca(mapa, grafo, resultado)
        eixos = animacao.figura.axes[0]
        artistas = [artista_gid(eixos, gid) for gid in (
            "animacao_visitados", "animacao_atual",
            "animacao_caminho", "animacao_contador"
        )]
        with self.assertRaises(ValueError):
            atualizar_quadro_exploracao(-1, grafo, resultado, *artistas)
        animacao.figura.canvas.draw()


class TestIntegracaoVisual(unittest.TestCase):
    def tearDown(self) -> None:
        plt.close("all")

    def test_figuras_salvas_em_png_temporario_e_fechadas(self) -> None:
        configuracao = Configuracao(seed=7, quantidade_obstaculos=0, n=3, k=4)
        mapa = gerar_mapa(configuracao)
        grafo = construir_prm(mapa, configuracao)
        buscas = medir_todas_buscas(grafo)
        figuras = {
            "mapa": visualizar_mapa(mapa),
            "prm": visualizar_prm(mapa, grafo, configuracao=configuracao),
            "busca": visualizar_busca(
                mapa, grafo, buscas["bfs"].resultado, buscas["bfs"]
            ),
            "comparacao": visualizar_comparacao(
                mapa, grafo, buscas, configuracao=configuracao
            ),
        }
        with tempfile.TemporaryDirectory() as temporario:
            for nome, figura in figuras.items():
                caminho = Path(temporario) / f"{nome}.png"
                figura.savefig(caminho, dpi=300)
                self.assertTrue(caminho.is_file())
                self.assertGreater(caminho.stat().st_size, 0)
                plt.close(figura)
                self.assertFalse(plt.fignum_exists(figura.number))
