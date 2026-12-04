"""Exportação real em diretórios temporários, sem experimentos oficiais."""

import csv
import json
import struct
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import matplotlib

matplotlib.use("Agg")

from matplotlib import pyplot as plt

from src.configuracao import Configuracao
from src.exportacao import (
    CSV_COLUNAS, ErroExportacao, VERSAO_ESQUEMA, exportar_buscas,
    exportar_configuracao, exportar_execucao, exportar_figuras,
    exportar_grafo, exportar_mapa, exportar_metricas_csv,
)
from src.geometria import Ponto, Retangulo
from src.grafo import Grafo
from src.mapa import Mapa, gerar_mapa
from src.metricas import (
    MedicaoPRM, calcular_metricas_grafo, medir_construcao_prm,
    medir_todas_buscas,
)


def preparar_caso():
    configuracao = Configuracao(seed=7, n=3, k=4, quantidade_obstaculos=0)
    mapa = gerar_mapa(configuracao)
    medicao = medir_construcao_prm(mapa, configuracao)
    resultados = medir_todas_buscas(medicao.grafo)
    return configuracao, mapa, medicao, resultados


def ler_json(caminho):
    with caminho.open(encoding="utf-8") as arquivo:
        return json.load(arquivo)


def dimensoes_png(caminho):
    with caminho.open("rb") as arquivo:
        cabecalho = arquivo.read(24)
    assert cabecalho[:8] == b"\x89PNG\r\n\x1a\n"
    return struct.unpack(">II", cabecalho[16:24])


class TestJSON(unittest.TestCase):
    def setUp(self):
        self.temporario = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporario.cleanup)
        self.pasta = Path(self.temporario.name)

    def test_configuracao_completa_e_metadados(self):
        configuracao = Configuracao(
            seed=7, n=3, k=4, quantidade_obstaculos=0,
            origem=(12.125, 4.5), destino=(83.75, 95.25),
        )
        caminho = exportar_configuracao(
            configuracao, self.pasta / "configuracao.json",
            algoritmos_executados=("bfs", "dfs"),
        )
        dados = ler_json(caminho)
        self.assertEqual(dados["versao_esquema"], VERSAO_ESQUEMA)
        self.assertEqual(dados["seed"], 7)
        self.assertEqual(dados["origem"], {"x": 12.125, "y": 4.5})
        self.assertEqual(dados["destino"], {"x": 83.75, "y": 95.25})
        self.assertEqual(dados["algoritmos_executados"], ["bfs", "dfs"])
        self.assertIn("exportado_em_utc", dados)
        self.assertEqual(dados["dimensao_minima_obstaculos"],
                         configuracao.dimensao_minima_obstaculos)

    def test_mapa_preserva_coordenadas_e_obstaculos(self):
        mapa = Mapa(120, 80, 7, Ponto(1.25, 2.5), Ponto(90, 75),
                    (Retangulo(12.25, 14.5, 8.125, 9.75),))
        dados = ler_json(exportar_mapa(mapa, self.pasta / "mapa.json"))
        self.assertEqual((dados["largura"], dados["altura"]), (120, 80))
        self.assertEqual(dados["origem"], {"x": 1.25, "y": 2.5})
        self.assertEqual(dados["quantidade_obstaculos"], 1)
        self.assertEqual(dados["obstaculos"], [
            {"x": 12.25, "y": 14.5, "largura": 8.125, "altura": 9.75}
        ])

    def test_grafo_preserva_isolados_componentes_e_pesos(self):
        grafo = Grafo()
        for nome, ponto in (("S", Ponto(0, 0)), ("A", Ponto(3, 4)),
                            ("G", Ponto(8, 8)), ("I", Ponto(90, 9))):
            grafo.adicionar_vertice(nome, ponto)
        grafo.adicionar_aresta("S", "A")
        dados = ler_json(exportar_grafo(grafo, self.pasta / "grafo.json"))
        self.assertEqual((dados["quantidade_vertices"],
                          dados["quantidade_arestas"]), (4, 1))
        self.assertEqual([v["identificador"] for v in dados["vertices"]],
                         ["S", "A", "G", "I"])
        self.assertEqual(dados["arestas"], [
            {"origem": "S", "destino": "A", "peso": 5.0}
        ])
        self.assertEqual(dados["grau_medio"], 0.5)

    def test_buscas_preservam_ordem_caminho_e_tempos(self):
        _, _, medicao, resultados = preparar_caso()
        dados = ler_json(exportar_buscas(resultados, self.pasta / "buscas.json"))
        self.assertEqual(len(dados["buscas"]), 3)
        for item in dados["buscas"]:
            metrica = resultados[item["algoritmo"].lower()]
            self.assertEqual(item["ordem_visitados"],
                             list(metrica.resultado.ordem_visitados))
            self.assertEqual(item["caminho"], list(metrica.resultado.caminho))
            self.assertEqual(item["distancia_total"], metrica.distancia_total)
            self.assertEqual(item["tempo_execucao_ns"],
                             metrica.tempo_execucao_ns)
            self.assertEqual(item["tempo_execucao_ms"],
                             metrica.tempo_execucao_ns / 1_000_000)

    def test_sem_solucao_serializa_null_e_visitados(self):
        grafo = Grafo()
        grafo.adicionar_vertice("S", Ponto(0, 0))
        grafo.adicionar_vertice("G", Ponto(1, 1))
        resultados = medir_todas_buscas(grafo)
        dados = ler_json(exportar_buscas(resultados, self.pasta / "buscas.json"))
        for item in dados["buscas"]:
            self.assertFalse(item["sucesso"])
            self.assertEqual(item["caminho"], [])
            self.assertIsNone(item["distancia_total"])
            self.assertEqual(item["ordem_visitados"], ["S"])
            self.assertGreaterEqual(item["tempo_execucao_ns"], 0)

    def test_nan_rejeitado_sem_arquivo_parcial(self):
        mapa = Mapa(100, 100, 7, Ponto(0, 0), Ponto(90, 90), ())
        object.__setattr__(mapa, "largura", float("nan"))
        caminho = self.pasta / "mapa.json"
        with self.assertRaises(ValueError):
            exportar_mapa(mapa, caminho)
        self.assertFalse(caminho.exists())
        self.assertEqual(list(self.pasta.iterdir()), [])

    def test_arquivo_existente_nao_e_sobrescrito(self):
        caminho = self.pasta / "configuracao.json"
        caminho.write_text("conteúdo anterior", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            exportar_configuracao(Configuracao(), caminho)
        self.assertEqual(caminho.read_text(encoding="utf-8"),
                         "conteúdo anterior")


class TestCSV(unittest.TestCase):
    def setUp(self):
        self.temporario = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporario.cleanup)
        self.pasta = Path(self.temporario.name)

    def test_cabecalho_ordem_precisao_e_linhas(self):
        configuracao, _, medicao, resultados = preparar_caso()
        caminho = exportar_metricas_csv(
            configuracao, medicao, resultados, self.pasta / "metricas.csv"
        )
        with caminho.open(encoding="utf-8", newline="") as arquivo:
            leitor = csv.DictReader(arquivo)
            self.assertEqual(tuple(leitor.fieldnames), CSV_COLUNAS)
            linhas = list(leitor)
        self.assertEqual(len(linhas), 3)
        self.assertEqual([linha["algoritmo"] for linha in linhas],
                         ["BFS", "DFS", "Dijkstra"])
        self.assertEqual(linhas[0]["sucesso"], "true")
        self.assertEqual(linhas[0]["seed"], "7")
        self.assertEqual(linhas[0]["grau_medio"],
                         str(medicao.metricas_grafo.grau_medio))
        self.assertEqual(linhas[0]["distancia_total"],
                         str(resultados["bfs"].distancia_total))
        self.assertEqual(linhas[0]["tempo_construcao_ns"],
                         str(medicao.tempo_construcao_ns))
        self.assertEqual(linhas[0]["tempo_busca_ns"],
                         str(resultados["bfs"].tempo_execucao_ns))
        self.assertEqual(float(linhas[0]["tempo_busca_ms"]),
                         resultados["bfs"].tempo_execucao_ns / 1_000_000)

    def test_sem_caminho_deixa_distancia_vazia(self):
        configuracao = Configuracao(n=1, k=1, quantidade_obstaculos=0)
        grafo = Grafo()
        grafo.adicionar_vertice("S", configuracao.origem)
        grafo.adicionar_vertice("V1", Ponto(50, 50))
        grafo.adicionar_vertice("G", configuracao.destino)
        medicao = MedicaoPRM(grafo, 123, calcular_metricas_grafo(grafo))
        resultados = medir_todas_buscas(grafo)
        caminho = exportar_metricas_csv(
            configuracao, medicao, resultados, self.pasta / "metricas.csv"
        )
        with caminho.open(encoding="utf-8", newline="") as arquivo:
            linhas = list(csv.DictReader(arquivo))
        self.assertTrue(all(linha["distancia_total"] == "" for linha in linhas))
        self.assertTrue(all(linha["sucesso"] == "false" for linha in linhas))
        self.assertTrue(all(linha["vertices_visitados"] == "1" for linha in linhas))

    def test_sem_busca_rejeitado(self):
        configuracao, _, medicao, _ = preparar_caso()
        with self.assertRaisesRegex(ValueError, "ao menos uma busca"):
            exportar_metricas_csv(configuracao, medicao, {},
                                  self.pasta / "metricas.csv")


class TestPNG(unittest.TestCase):
    def setUp(self):
        self.temporario = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporario.cleanup)
        self.pasta = Path(self.temporario.name)

    def tearDown(self):
        plt.close("all")

    def test_png_parcial_nao_abre_janela_e_preserva_figura_alheia(self):
        _, mapa, medicao, resultados = preparar_caso()
        alheia = plt.figure()
        with patch.object(plt, "show") as mostrar:
            arquivos = exportar_figuras(
                mapa, medicao.grafo, {"bfs": resultados["bfs"]},
                self.pasta, dpi=45,
            )
        self.assertEqual(set(arquivos), {"mapa.png", "prm.png", "bfs.png"})
        mostrar.assert_not_called()
        self.assertTrue(plt.fignum_exists(alheia.number))
        self.assertEqual(plt.get_fignums(), [alheia.number])
        for caminho in arquivos.values():
            self.assertGreater(caminho.stat().st_size, 100)
            largura, altura = dimensoes_png(caminho)
            self.assertGreater(largura, 100)
            self.assertGreater(altura, 100)

    def test_comparacao_gerada_apenas_com_tres_buscas(self):
        _, mapa, medicao, resultados = preparar_caso()
        arquivos = exportar_figuras(mapa, medicao.grafo, resultados,
                                    self.pasta, dpi=35)
        self.assertEqual(set(arquivos), {
            "mapa.png", "prm.png", "bfs.png", "dfs.png",
            "dijkstra.png", "comparacao.png",
        })
        self.assertEqual(plt.get_fignums(), [])

    def test_dpi_configuravel_e_invalido(self):
        _, mapa, medicao, _ = preparar_caso()
        with self.assertRaises(ValueError):
            exportar_figuras(mapa, medicao.grafo, {}, self.pasta, dpi=0)
        baixa = exportar_figuras(mapa, medicao.grafo, {},
                                 self.pasta / "baixa", dpi=40)
        alta = exportar_figuras(mapa, medicao.grafo, {},
                                self.pasta / "alta", dpi=80)
        self.assertGreater(dimensoes_png(alta["mapa.png"])[0],
                           dimensoes_png(baixa["mapa.png"])[0])


class TestIntegracao(unittest.TestCase):
    def setUp(self):
        self.temporario = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporario.cleanup)
        self.pasta = Path(self.temporario.name)

    def tearDown(self):
        plt.close("all")

    def test_exportacao_completa_e_preservacao(self):
        configuracao, mapa, medicao, resultados = preparar_caso()
        vertices = medicao.grafo.listar_vertices()
        arestas = medicao.grafo.listar_arestas()
        buscas = {nome: metrica.resultado for nome, metrica in resultados.items()}
        with patch("src.metricas.medir_busca") as medir, patch(
            "src.prm.construir_prm"
        ) as construir:
            exportacao = exportar_execucao(
                configuracao, mapa, medicao, resultados, self.pasta,
                formatos="all",
            )
        medir.assert_not_called()
        construir.assert_not_called()
        self.assertEqual(len(exportacao.arquivos), 11)
        self.assertTrue(all(caminho.is_file()
                            for caminho in exportacao.arquivos.values()))
        self.assertEqual(medicao.grafo.listar_vertices(), vertices)
        self.assertEqual(medicao.grafo.listar_arestas(), arestas)
        self.assertEqual({nome: metrica.resultado for nome, metrica
                          in resultados.items()}, buscas)

    def test_nomes_exclusivos_e_exportacao_parcial(self):
        configuracao, mapa, medicao, resultados = preparar_caso()
        primeira = exportar_execucao(
            configuracao, mapa, medicao, {"bfs": resultados["bfs"]},
            self.pasta, "json",
        )
        segunda = exportar_execucao(
            configuracao, mapa, medicao, {"bfs": resultados["bfs"]},
            self.pasta, "json",
        )
        self.assertEqual(primeira.diretorio.name, "execucao_001")
        self.assertEqual(segunda.diretorio.name, "execucao_002")
        self.assertIn("desenvolvimento/seed_7/N_3_K_4", str(primeira.diretorio))
        self.assertEqual(set(primeira.arquivos), {
            "configuracao.json", "mapa.json", "grafo.json", "buscas.json"
        })
        self.assertEqual(ler_json(primeira.arquivos["buscas.json"])["algoritmos_executados"],
                         ["BFS"])
        self.assertEqual(len(list(primeira.diretorio.iterdir())), 4)

    def test_png_sem_buscas_e_json_vazio(self):
        configuracao, mapa, medicao, _ = preparar_caso()
        png = exportar_execucao(configuracao, mapa, medicao, {},
                                self.pasta, "png")
        self.assertEqual(set(png.arquivos), {
            "configuracao.json", "mapa.png", "prm.png"
        })
        json_saida = exportar_execucao(configuracao, mapa, medicao, {},
                                       self.pasta, "json")
        self.assertEqual(ler_json(json_saida.arquivos["buscas.json"])["buscas"], [])

    def test_inconsistencia_rejeitada_antes_de_criar_diretorio(self):
        configuracao, mapa, medicao, resultados = preparar_caso()
        with self.assertRaises(ValueError):
            exportar_execucao(replace(configuracao, seed=8), mapa, medicao,
                              resultados, self.pasta, "json")
        self.assertEqual(list(self.pasta.iterdir()), [])

    def test_formato_reservado_e_diretorio_invalido(self):
        configuracao, mapa, medicao, resultados = preparar_caso()
        for formato in ("gif", "", []):
            with self.subTest(formato=formato), self.assertRaises(ValueError):
                exportar_execucao(configuracao, mapa, medicao, resultados,
                                  self.pasta, formato)
        with self.assertRaises(ValueError):
            exportar_execucao(configuracao, mapa, medicao, resultados,
                              self.pasta / "experimentos_oficiais", "json")
        arquivo = self.pasta / "arquivo"
        arquivo.write_text("original", encoding="utf-8")
        with self.assertRaises(OSError):
            exportar_execucao(configuracao, mapa, medicao, resultados,
                              arquivo, "json")
        self.assertEqual(arquivo.read_text(encoding="utf-8"), "original")

    def test_falha_parcial_informa_arquivos_concluidos(self):
        configuracao, mapa, medicao, resultados = preparar_caso()
        with patch("src.exportacao.exportar_grafo",
                   side_effect=OSError("disco indisponível")):
            with self.assertRaises(ErroExportacao) as captura:
                exportar_execucao(configuracao, mapa, medicao, resultados,
                                  self.pasta, "json")
        erro = captura.exception
        self.assertEqual(set(erro.arquivos), {"configuracao.json", "mapa.json"})
        self.assertTrue(all(caminho.exists() for caminho in erro.arquivos.values()))
        self.assertIn("disco indisponível", str(erro))


if __name__ == "__main__":
    unittest.main()
