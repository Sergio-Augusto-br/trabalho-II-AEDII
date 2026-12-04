"""Testes da infraestrutura experimental com casos pequenos e temporários."""

import csv
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import FrozenInstanceError
from pathlib import Path
from unittest.mock import patch

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt

import main
from src.configuracao import Configuracao
from src.experimentos import (
    AUTORIZACAO_OFICIAL, ConfiguracaoExperimento, consolidar_resultados,
    estatisticas_construcao, executar_bateria_oficial,
    executar_bateria_desenvolvimento, exportar_resultados_consolidados,
    gerar_graficos_experimentais, planejar_experimentos, resumir_observacoes,
)
from src.experimentos import _salvar_json as salvar_json_original
from src.mapa import gerar_mapa
from src.metricas import medir_busca, medir_construcao_prm


def configuracao(diretorio, **mudancas):
    dados = dict(
        base=Configuracao(seed=7, n=3, k=2, quantidade_obstaculos=0),
        valores_n=(3, 6), k=2, diretorio_base=Path(diretorio),
        formatos=frozenset(("json", "csv")), identificador="teste",
    )
    dados.update(mudancas)
    return ConfiguracaoExperimento(**dados)


class TestPlanejamento(unittest.TestCase):
    def test_executor_oficial_exige_autorizacao_e_protocolo(self):
        oficial = ConfiguracaoExperimento(repeticoes_busca=5)
        with patch("src.experimentos._executar_bateria") as executar:
            with self.assertRaises(PermissionError):
                executar_bateria_oficial(oficial, autorizacao="")
            with self.assertRaises(ValueError):
                executar_bateria_oficial(
                    ConfiguracaoExperimento(repeticoes_busca=1),
                    autorizacao=AUTORIZACAO_OFICIAL,
                )
            executar.assert_not_called()
            executar_bateria_oficial(
                oficial, autorizacao=AUTORIZACAO_OFICIAL
            )
            executar.assert_called_once_with(oficial, "experimentos_oficiais")

    def test_planejamento_oficial_nao_executa(self):
        c = ConfiguracaoExperimento()
        with patch("src.experimentos.gerar_mapa") as mapa, patch(
            "src.experimentos.medir_construcao_prm"
        ) as prm, patch("src.experimentos.medir_busca") as busca:
            plano = planejar_experimentos(c)
        self.assertEqual((plano.mapas, plano.grafos, plano.buscas), (1, 4, 12))
        mapa.assert_not_called()
        prm.assert_not_called()
        busca.assert_not_called()

    def test_validacoes_e_imutabilidade(self):
        with tempfile.TemporaryDirectory() as pasta:
            c = configuracao(pasta)
            with self.assertRaises(FrozenInstanceError):
                c.k = 3
            casos = (
                {"valores_n": ()}, {"valores_n": (3, 3)},
                {"valores_n": (1,), "k": 3}, {"valores_n": (0,)},
                {"repeticoes_construcao": 0}, {"repeticoes_busca": -1},
                {"algoritmos": ()}, {"algoritmos": ("astar",)},
                {"algoritmos": ("bfs", "bfs")}, {"identificador": "../escape"},
                {"formatos": frozenset(("gif",))},
            )
            for dados in casos:
                with self.subTest(dados=dados), self.assertRaises(
                    (ValueError, TypeError)
                ):
                    configuracao(pasta, **dados)

    def test_repeticoes_e_algoritmos_no_plano(self):
        with tempfile.TemporaryDirectory() as pasta:
            c = configuracao(
                pasta, repeticoes_construcao=2, repeticoes_busca=3,
                algoritmos=("dfs",),
            )
            p = planejar_experimentos(c)
            self.assertEqual((p.mapas, p.grafos, p.buscas), (1, 4, 12))

    def test_bloqueio_api_sem_criar_diretorio(self):
        with tempfile.TemporaryDirectory() as pasta:
            for valores in ((50,), (100,), (200,), (500,), (3, 6, 9, 12)):
                with self.subTest(valores=valores):
                    c = configuracao(pasta, valores_n=valores)
                    with patch("src.experimentos.gerar_mapa") as mapa:
                        with self.assertRaises(ValueError):
                            executar_bateria_desenvolvimento(c)
                    mapa.assert_not_called()
            self.assertFalse((Path(pasta) / "desenvolvimento").exists())
            self.assertFalse((Path(pasta) / "experimentos_oficiais").exists())
            with self.assertRaises(ValueError):
                configuracao(Path(pasta) / "experimentos_oficiais")


class TestExecucao(unittest.TestCase):
    def test_reutiliza_mapa_e_grafo_e_preserva_dados(self):
        with tempfile.TemporaryDirectory() as pasta:
            c = configuracao(
                pasta, repeticoes_construcao=2, repeticoes_busca=2,
            )
            mapas, grafos_busca = [], []
            def mapa_espiao(config):
                resultado = gerar_mapa(config)
                mapas.append(resultado)
                return resultado
            def busca_espia(grafo, origem, destino, algoritmo):
                grafos_busca.append(grafo)
                return medir_busca(grafo, origem, destino, algoritmo)
            with patch("src.experimentos.gerar_mapa", side_effect=mapa_espiao), patch(
                "src.experimentos.medir_busca", side_effect=busca_espia
            ):
                bateria = executar_bateria_desenvolvimento(c)
            self.assertEqual(bateria.estado, "concluida")
            self.assertEqual(len(mapas), 1)
            self.assertIs(bateria.mapa, mapas[0])
            self.assertEqual(len(bateria.execucoes), 4)
            self.assertEqual(len(grafos_busca), 24)
            self.assertEqual(len(consolidar_resultados(bateria)), 24)
            self.assertEqual(
                set(e.configuracao.seed for e in bateria.execucoes), {7}
            )
            for e in bateria.execucoes:
                self.assertEqual(e.medicao_prm.grafo.quantidade_vertices(),
                                 e.configuracao.n + 2)
                e.medicao_prm.grafo.validar_integridade()
                self.assertEqual(e.configuracao.origem, bateria.mapa.origem)
                self.assertEqual(e.configuracao.destino, bateria.mapa.destino)
                self.assertEqual(e.configuracao.quantidade_obstaculos,
                                 len(bateria.mapa.obstaculos))
                self.assertEqual(
                    sum(g is e.medicao_prm.grafo for g in grafos_busca), 6
                )
            menor = bateria.execucoes[0].medicao_prm.grafo
            maior = bateria.execucoes[2].medicao_prm.grafo
            for indice in range(1, 4):
                nome = f"V{indice}"
                self.assertEqual(
                    menor.obter_vertice(nome).ponto,
                    maior.obter_vertice(nome).ponto,
                )
            self.assertEqual(estatisticas_construcao(bateria, 3).quantidade, 2)
            self.assertEqual(estatisticas_construcao(bateria, 6).quantidade, 2)
            self.assertEqual(
                {linha["repeticao_busca"] for linha in consolidar_resultados(bateria)},
                {1, 2},
            )
            with (bateria.diretorio / "resultados_consolidados.csv").open(
                newline="", encoding="utf-8"
            ) as arquivo:
                self.assertEqual(len(list(csv.DictReader(arquivo))), 24)
            protocolo = json.loads(
                (bateria.diretorio / "protocolo.json").read_text(encoding="utf-8")
            )
            self.assertEqual(protocolo["tipo"], "desenvolvimento")
            self.assertEqual(protocolo["configuracao_base"]["seed"], 7)
            self.assertEqual(protocolo["grafos_previstos"], 4)
            self.assertFalse((Path(pasta) / "experimentos_oficiais").exists())

    def test_busca_sem_solucao_e_distancia_nula(self):
        with tempfile.TemporaryDirectory() as pasta:
            c = configuracao(pasta, valores_n=(3,), k=1)
            bateria = executar_bateria_desenvolvimento(c)
            linhas = consolidar_resultados(bateria)
            self.assertEqual(len(linhas), 3)
            falhas = [linha for linha in linhas if not linha["sucesso"]]
            self.assertTrue(falhas)
            self.assertTrue(all(linha["distancia_total"] is None for linha in falhas))
            self.assertTrue(all(linha["conecta_s_g"] is False for linha in linhas))
            self.assertFalse(bateria.execucoes[0].conecta_s_g)
            self.assertEqual(bateria.estado, "concluida")
            with (bateria.diretorio / "resultados_consolidados.csv").open(
                newline="", encoding="utf-8"
            ) as arquivo:
                csv_linhas = list(csv.DictReader(arquivo))
            self.assertTrue(all(linha["distancia_total"] == ""
                                for linha in csv_linhas if linha["sucesso"] == "False"))

    def test_falha_construcao_preserva_outras_execucoes(self):
        with tempfile.TemporaryDirectory() as pasta:
            c = configuracao(pasta)
            chamadas = 0
            def construir(mapa, conf):
                nonlocal chamadas
                chamadas += 1
                if chamadas == 1:
                    raise RuntimeError("falha artificial controlada")
                return medir_construcao_prm(mapa, conf)
            with patch("src.experimentos.medir_construcao_prm", side_effect=construir):
                bateria = executar_bateria_desenvolvimento(c)
            self.assertEqual(bateria.estado, "parcial")
            self.assertEqual(len(bateria.execucoes), 1)
            self.assertEqual(len(consolidar_resultados(bateria)), 3)
            self.assertEqual(bateria.falhas[0].etapa, "construcao_prm")
            self.assertTrue((bateria.diretorio / "estado.json").exists())

    def test_falha_de_busca_nao_descarta_restantes(self):
        with tempfile.TemporaryDirectory() as pasta:
            c = configuracao(pasta, valores_n=(3,))
            def busca(grafo, origem, destino, algoritmo):
                if algoritmo == "dfs":
                    raise RuntimeError("falha artificial controlada")
                return medir_busca(grafo, origem, destino, algoritmo)
            with patch("src.experimentos.medir_busca", side_effect=busca):
                bateria = executar_bateria_desenvolvimento(c)
            self.assertEqual(bateria.estado, "parcial")
            self.assertEqual(len(consolidar_resultados(bateria)), 2)
            self.assertEqual(bateria.falhas[0].algoritmo, "dfs")

    def test_falha_mapa_e_interrupcao(self):
        with tempfile.TemporaryDirectory() as pasta:
            c = configuracao(pasta, valores_n=(3,))
            with patch("src.experimentos.gerar_mapa", side_effect=RuntimeError("mapa")):
                resultado = executar_bateria_desenvolvimento(c)
            self.assertEqual(resultado.estado, "parcial")
            self.assertIsNone(resultado.mapa)
            self.assertEqual(resultado.execucoes, [])
            self.assertEqual(resultado.falhas[0].etapa, "mapa_invalido")
            with patch("src.experimentos.medir_construcao_prm",
                       side_effect=KeyboardInterrupt):
                interrompido = executar_bateria_desenvolvimento(c)
            self.assertEqual(interrompido.estado, "interrompida")
            self.assertEqual(interrompido.falhas[0].etapa, "interrupcao")

    def test_falha_protocolo_e_classificada_como_exportacao(self):
        with tempfile.TemporaryDirectory() as pasta:
            def salvar(caminho, dados):
                if caminho.name == "protocolo.json":
                    raise OSError("falha artificial controlada")
                return salvar_json_original(caminho, dados)
            with patch("src.experimentos._salvar_json", side_effect=salvar):
                bateria = executar_bateria_desenvolvimento(
                    configuracao(pasta, valores_n=(3,))
                )
            self.assertEqual(bateria.estado, "parcial")
            self.assertEqual(bateria.falhas[0].etapa, "exportacao_protocolo")
            self.assertEqual(len(consolidar_resultados(bateria)), 3)

    def test_exportacao_sem_sobrescrever(self):
        with tempfile.TemporaryDirectory() as pasta:
            bateria = executar_bateria_desenvolvimento(
                configuracao(pasta, valores_n=(3,))
            )
            caminho = bateria.diretorio / "resultados_consolidados.csv"
            original = caminho.read_bytes()
            with self.assertRaises(FileExistsError):
                exportar_resultados_consolidados(bateria, caminho)
            self.assertEqual(caminho.read_bytes(), original)
            segunda = executar_bateria_desenvolvimento(
                configuracao(pasta, valores_n=(3,))
            )
            self.assertNotEqual(segunda.diretorio, bateria.diretorio)

    def test_exportacao_png_e_falha_parcial(self):
        with tempfile.TemporaryDirectory() as pasta:
            c = configuracao(
                pasta, valores_n=(3,), formatos=frozenset(("png",)),
            )
            bateria = executar_bateria_desenvolvimento(c)
            self.assertEqual(bateria.estado, "concluida")
            self.assertEqual(len(list(bateria.diretorio.rglob("*.png"))), 9)
            self.assertGreater((bateria.diretorio / "mapa.png").stat().st_size, 0)
            with patch("src.experimentos.exportar_grafo",
                       side_effect=OSError("falha artificial controlada")):
                parcial = executar_bateria_desenvolvimento(
                    configuracao(pasta, valores_n=(3,))
                )
            self.assertEqual(parcial.estado, "parcial")
            self.assertEqual(len(consolidar_resultados(parcial)), 3)
            self.assertEqual(parcial.falhas[0].etapa, "exportacao_execucao")
            self.assertTrue(
                (parcial.diretorio / "resultados_consolidados.csv").exists()
            )

    def test_interrupcao_na_exportacao_mantem_medicoes(self):
        with tempfile.TemporaryDirectory() as pasta:
            with patch("src.experimentos.exportar_grafo",
                       side_effect=KeyboardInterrupt):
                bateria = executar_bateria_desenvolvimento(
                    configuracao(pasta, valores_n=(3,))
                )
            self.assertEqual(bateria.estado, "interrompida")
            self.assertEqual(len(consolidar_resultados(bateria)), 3)
            self.assertTrue((bateria.diretorio / "estado.json").exists())


class TestEstatisticasEGraficos(unittest.TestCase):
    def test_estatisticas_e_ausencia(self):
        vazio = resumir_observacoes((None, None))
        self.assertEqual(vazio.quantidade, 0)
        self.assertIsNone(vazio.media)
        um = resumir_observacoes((None, 5))
        self.assertEqual((um.quantidade, um.media), (1, 5))
        self.assertIsNone(um.desvio_padrao_amostral)
        resumo = resumir_observacoes((1, 2, 3, None))
        self.assertEqual(
            (resumo.quantidade, resumo.media, resumo.mediana,
             resumo.minimo, resumo.maximo, resumo.desvio_padrao_amostral),
            (3, 2, 2, 1, 3, 1),
        )
        with self.assertRaises(ValueError):
            resumir_observacoes((float("nan"),))

    def test_gex_figuras_e_salvamento_sem_nova_busca(self):
        with tempfile.TemporaryDirectory() as pasta:
            bateria = executar_bateria_desenvolvimento(
                configuracao(pasta, valores_n=(3,))
            )
            with patch("src.experimentos.medir_busca") as busca:
                figuras = gerar_graficos_experimentais(bateria)
            busca.assert_not_called()
            self.assertEqual(set(figuras), {f"GEX-{i:02d}" for i in range(1, 9)})
            try:
                for figura in figuras.values():
                    self.assertEqual(len(figura.axes), 1)
                    self.assertIn("N", figura.axes[0].get_xlabel())
                    self.assertNotEqual(figura.axes[0].get_ylabel(), "")
                    self.assertEqual(len(figura.axes[0].containers), 0)
                arquivo = Path(pasta) / "grafico.png"
                figuras["GEX-01"].savefig(arquivo, dpi=300)
                self.assertGreater(arquivo.stat().st_size, 0)
            finally:
                for figura in figuras.values():
                    plt.close(figura)

    def test_gex_sucesso_distingue_algoritmos_e_ausencia(self):
        with tempfile.TemporaryDirectory() as pasta:
            bateria = executar_bateria_desenvolvimento(
                configuracao(pasta, valores_n=(3,), k=1)
            )
            figuras = gerar_graficos_experimentais(bateria)
            try:
                eixo = figuras["GEX-08"].axes[0]
                self.assertEqual([t.get_text() for t in eixo.get_yticklabels()],
                                 ["BFS", "DFS", "Dijkstra"])
                self.assertEqual(len(eixo.collections), 3)
                self.assertEqual(
                    sorted(float(c.get_offsets()[0, 1]) for c in eixo.collections),
                    [0.0, 1.0, 2.0],
                )
                pontos_distancia = sum(
                    len(c.get_offsets())
                    for c in figuras["GEX-05"].axes[0].collections
                )
                self.assertEqual(pontos_distancia, 0)
            finally:
                for figura in figuras.values():
                    plt.close(figura)


class TestBloqueioCLI(unittest.TestCase):
    def executar(self, argumentos):
        saida, erros = io.StringIO(), io.StringIO()
        with redirect_stdout(saida), redirect_stderr(erros):
            codigo = main.main(argumentos)
        return codigo, saida.getvalue(), erros.getvalue()

    def test_bloqueio_e_dry_run_sem_operacoes(self):
        with tempfile.TemporaryDirectory() as pasta:
            with patch("src.experimentos.gerar_mapa") as mapa, patch(
                "src.experimentos.medir_construcao_prm"
            ) as prm, patch("src.experimentos.medir_busca") as busca:
                codigo, saida, _ = self.executar(["--experiment"])
                self.assertEqual(codigo, 1)
                self.assertIn("bloqueados", saida)
                codigo, saida, _ = self.executar([
                    "--experiment", "--dry-run", "--output", pasta
                ])
                self.assertEqual(codigo, 0)
                self.assertIn("4 PRMs", saida)
                self.assertIn("nenhum mapa", saida)
                codigo, _, erros = self.executar([
                    "--experiment", "--development", "--n-values",
                    "50", "100", "200", "500", "--output", pasta
                ])
                self.assertEqual(codigo, 1)
                self.assertIn("bloqueados", erros)
            mapa.assert_not_called()
            prm.assert_not_called()
            busca.assert_not_called()
            self.assertEqual(list(Path(pasta).iterdir()), [])

    def test_menu_nao_executa_experimentos(self):
        sessao = main.Sessao()
        with patch("builtins.input", side_effect=("14", "0")), patch(
            "src.experimentos.executar_bateria_desenvolvimento"
        ) as executar, redirect_stdout(io.StringIO()) as saida:
            codigo = main.menu_interativo(sessao)
        self.assertEqual(codigo, 0)
        self.assertIn("bloqueados", saida.getvalue())
        executar.assert_not_called()
        self.assertIsNone(sessao.mapa)

    def test_cli_desenvolvimento_reduzido(self):
        with tempfile.TemporaryDirectory() as pasta:
            codigo, saida, erros = self.executar([
                "--experiment", "--development", "--n-values", "3", "6",
                "--k", "2", "--seed", "7", "--obstacles", "0",
                "--output", pasta, "--export", "csv",
            ])
            self.assertEqual((codigo, erros), (0, ""))
            self.assertIn("2 PRMs", saida)
            self.assertIn("6 buscas", saida)
            arquivos = list(Path(pasta).rglob("resultados_consolidados.csv"))
            self.assertEqual(len(arquivos), 1)
            self.assertFalse((Path(pasta) / "experimentos_oficiais").exists())


if __name__ == "__main__":
    unittest.main()
