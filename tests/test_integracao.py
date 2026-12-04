"""Testes integrados reduzidos da Etapa 12; sem bateria oficial."""

from __future__ import annotations

import csv
import io
import json
import os
import random
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt  # noqa: E402
from matplotlib.animation import FuncAnimation  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402

from main import Sessao, exportar_sessao, menu_interativo, tabela_buscas  # noqa: E402
from src.configuracao import Configuracao  # noqa: E402
from src.experimentos import (  # noqa: E402
    ConfiguracaoExperimento, consolidar_resultados,
    executar_bateria_desenvolvimento, estatisticas_construcao,
    gerar_graficos_experimentais,
)
from src.exportacao import ErroExportacao, exportar_execucao  # noqa: E402
from src.geometria import Ponto, Retangulo, ponto_livre, segmento_livre  # noqa: E402
from src.grafo import Grafo  # noqa: E402
from src.mapa import existe_caminho_fisico, gerar_mapa, validar_mapa  # noqa: E402
from src.metricas import (  # noqa: E402
    calcular_metricas_grafo, medir_construcao_prm, medir_todas_buscas,
    tempo_ns_para_ms,
)
from src.prm import validar_prm  # noqa: E402
import src.metricas as modulo_metricas  # noqa: E402
from src.visualizacao import (  # noqa: E402
    CORES, animar_busca, atualizar_quadro_exploracao, visualizar_busca,
    visualizar_comparacao, visualizar_mapa, visualizar_prm,
)

RAIZ = Path(__file__).resolve().parents[1]
PYTHON = RAIZ / ".venv" / "bin" / "python"


def configuracao(**mudancas: object) -> Configuracao:
    """Fixture determinística pequena."""
    return replace(Configuracao(seed=7, n=8, k=3,
                                quantidade_obstaculos=1), **mudancas)


def executar(c: Configuracao):
    """Constrói um mapa, um PRM e as três buscas reais."""
    mapa = gerar_mapa(c)
    medicao = medir_construcao_prm(mapa, c)
    return mapa, medicao, medir_todas_buscas(medicao.grafo)


def ler_json(caminho: Path):
    with caminho.open(encoding="utf-8") as arquivo:
        return json.load(arquivo)


def ler_csv(caminho: Path):
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


def cli(*args: str, entrada: str | None = None):
    """Executa o ponto de entrada como usuário do terminal, com timeout."""
    return subprocess.run(
        [str(PYTHON), "main.py", *args], cwd=RAIZ,
        env={**os.environ, "MPLBACKEND": "Agg"},
        input=entrada, capture_output=True, text=True, timeout=20, check=False,
    )


class TestesIntegrados(unittest.TestCase):
    """Contratos cruzados entre domínio, interface, figuras e arquivos."""

    def tearDown(self) -> None:
        plt.close("all")

    def test_fluxo_completo_e_leitura_das_exportacoes(self) -> None:
        """TI-01/10/11: fluxo real, métricas e leitura dos três formatos."""
        c = configuracao()
        mapa, medicao, buscas = executar(c)
        self.assertTrue(existe_caminho_fisico(mapa))
        validar_mapa(mapa, c)
        validar_prm(medicao.grafo, mapa, c)
        grafo = medicao.grafo
        self.assertEqual(medicao.metricas_grafo, calcular_metricas_grafo(grafo))
        self.assertEqual(grafo.quantidade_vertices(), c.n + 2)
        self.assertEqual(grafo.grau_medio(), 2 * grafo.quantidade_arestas() / (c.n + 2))
        figuras = [visualizar_mapa(mapa), visualizar_prm(mapa, grafo, configuracao=c)]
        figuras += [visualizar_busca(mapa, grafo, m.resultado, m)
                    for m in buscas.values()]
        figuras.append(visualizar_comparacao(mapa, grafo, buscas, configuracao=c))
        self.assertEqual(len(figuras), 6)
        with tempfile.TemporaryDirectory() as tmp:
            primeira = exportar_execucao(c, mapa, medicao, buscas, tmp)
            segunda = exportar_execucao(c, mapa, medicao, buscas, tmp,
                                       formatos="json")
            self.assertNotEqual(primeira.diretorio, segunda.diretorio)
            self.assertEqual(set(primeira.arquivos), {
                "configuracao.json", "mapa.json", "grafo.json", "buscas.json",
                "metricas.csv", "mapa.png", "prm.png", "bfs.png", "dfs.png",
                "dijkstra.png", "comparacao.png",
            })
            self.assertTrue(all(p.is_file() and p.stat().st_size > 0
                                for p in primeira.arquivos.values()))
            dc = ler_json(primeira.arquivos["configuracao.json"])
            dm = ler_json(primeira.arquivos["mapa.json"])
            dg = ler_json(primeira.arquivos["grafo.json"])
            db = ler_json(primeira.arquivos["buscas.json"])
            linhas = ler_csv(primeira.arquivos["metricas.csv"])
            self.assertEqual((dc["seed"], dc["n"], dc["k"]), (c.seed, c.n, c.k))
            self.assertEqual(dm["obstaculos"], [
                dict(x=o.x, y=o.y, largura=o.largura, altura=o.altura)
                for o in mapa.obstaculos])
            self.assertEqual(dg["vertices"], [
                dict(identificador=v.identificador, x=v.ponto.x, y=v.ponto.y)
                for v in grafo.listar_vertices()])
            self.assertEqual(dg["arestas"], [
                dict(origem=a.origem, destino=a.destino, peso=a.peso)
                for a in grafo.listar_arestas()])
            self.assertEqual(len(dg["arestas"]), grafo.quantidade_arestas())
            self.assertEqual(len(linhas), 3)
            for dado in db["buscas"]:
                m = buscas[dado["algoritmo"].lower()]
                r = m.resultado
                linha = next(x for x in linhas if x["algoritmo"] == r.algoritmo)
                self.assertEqual(dado["ordem_visitados"], list(r.ordem_visitados))
                self.assertEqual(dado["caminho"], list(r.caminho))
                self.assertEqual(dado["distancia_total"], r.distancia_total)
                self.assertEqual(dado["tempo_execucao_ns"], m.tempo_execucao_ns)
                self.assertEqual(int(linha["tempo_busca_ns"]), m.tempo_execucao_ns)
                self.assertEqual(int(linha["tempo_construcao_ns"]),
                                 medicao.tempo_construcao_ns)
                self.assertEqual(int(linha["vertices_visitados"]),
                                 len(r.ordem_visitados))
                self.assertEqual(int(linha["arestas_caminho"]),
                                 len(r.caminho)-1 if r.sucesso else 0)
                if r.sucesso:
                    self.assertEqual(float(linha["distancia_total"]),
                                     r.distancia_total)
                self.assertEqual(tempo_ns_para_ms(m.tempo_execucao_ns),
                                 m.tempo_execucao_ns / 1_000_000)
            self.assertEqual(ler_json(segunda.arquivos["buscas.json"])["buscas"],
                             db["buscas"])

    def test_reprodutibilidade_sem_random_global(self) -> None:
        """TI-02: dados determinísticos iguais; relógios excluídos."""
        estado = random.getstate()
        uma = executar(configuracao())
        outra = executar(configuracao())
        self.assertEqual(random.getstate(), estado)
        self.assertEqual(uma[0], outra[0])
        self.assertEqual(uma[1].grafo.listar_vertices(),
                         outra[1].grafo.listar_vertices())
        self.assertEqual(uma[1].grafo.listar_arestas(),
                         outra[1].grafo.listar_arestas())
        self.assertEqual(uma[1].metricas_grafo, outra[1].metricas_grafo)
        self.assertEqual({k: m.resultado for k, m in uma[2].items()},
                         {k: m.resultado for k, m in outra[2].items()})

    def test_sessao_n_k_e_ambiente(self) -> None:
        """TI-03 a TI-06: invalidação seletiva e alteração rejeitada."""
        sessao = Sessao(configuracao(n=3, k=2))
        mapa = sessao.garantir_mapa()
        inicial = sessao.garantir_prm()
        sessao.executar_todas()
        sessao.atualizar_configuracao(n=5)
        self.assertIs(sessao.mapa, mapa)
        self.assertIsNone(sessao.medicao_prm)
        self.assertFalse(sessao.buscas)
        maior = sessao.garantir_prm()
        self.assertEqual(maior.grafo.listar_vertices()[1:4],
                         inicial.grafo.listar_vertices()[1:4])
        sessao.executar_busca("bfs")
        sessao.atualizar_configuracao(k=3)
        self.assertIs(sessao.mapa, mapa)
        self.assertIsNone(sessao.medicao_prm)
        self.assertFalse(sessao.buscas)
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                exportar_sessao(sessao, "json", tmp)
        outro_k = sessao.garantir_prm()
        self.assertEqual(outro_k.grafo.listar_vertices(), maior.grafo.listar_vertices())
        for mudanca in ({"seed": 8}, {"quantidade_obstaculos": 2},
                        {"dimensao_minima_obstaculos": 7},
                        {"dimensao_maxima_obstaculos": 18},
                        {"origem": (7, 6)}, {"destino": (94, 93)}):
            sessao.executar_busca("bfs")
            sessao.atualizar_configuracao(**mudanca)
            self.assertIsNone(sessao.mapa)
            self.assertIsNone(sessao.medicao_prm)
            self.assertFalse(sessao.buscas)
            validar_mapa(sessao.garantir_mapa(), sessao.configuracao)
        antes = (sessao.configuracao, sessao.mapa, sessao.medicao_prm,
                 dict(sessao.buscas))
        for mudanca in ({"n": 0}, {"k": 20}, {"largura": 90},
                        {"origem": (101, 5)}):
            with self.assertRaises((ValueError, TypeError)):
                sessao.atualizar_configuracao(**mudanca)
            self.assertEqual((sessao.configuracao, sessao.mapa,
                              sessao.medicao_prm, sessao.buscas), antes)

    def test_prm_desconectado_e_ausencia_de_solucao(self) -> None:
        """TI-07: mapa fisicamente livre não garante conexão PRM."""
        c = configuracao(n=3, k=1, quantidade_obstaculos=0)
        mapa, medicao, buscas = executar(c)
        self.assertTrue(existe_caminho_fisico(mapa))
        self.assertFalse(any(m.sucesso for m in buscas.values()))
        self.assertIn("N/D", tabela_buscas(buscas))
        with tempfile.TemporaryDirectory() as tmp:
            arquivos = exportar_execucao(c, mapa, medicao, buscas, tmp,
                                         formatos=("csv", "json"))
            for dado in ler_json(arquivos.arquivos["buscas.json"])["buscas"]:
                self.assertIsNone(dado["distancia_total"])
                self.assertEqual(dado["caminho"], [])
                self.assertTrue(dado["ordem_visitados"])
            self.assertTrue(all(l["distancia_total"] == "" for l in
                                ler_csv(arquivos.arquivos["metricas.csv"])))
        for m in buscas.values():
            figura = visualizar_busca(mapa, medicao.grafo, m.resultado, m)
            self.assertFalse(any(l.get_gid() == "caminho_busca"
                                 for l in figura.axes[0].lines))
            self.assertEqual(m.resultado.caminho, ())
            self.assertIsNone(m.distancia_total)
        animacao = animar_busca(mapa, medicao.grafo, buscas["bfs"].resultado)
        eixo = animacao.figura.axes[0]
        artistas = {x.get_gid(): x for x in [*eixo.collections, *eixo.lines,
                                             *eixo.texts] if x.get_gid()}
        r = buscas["bfs"].resultado
        atualizar_quadro_exploracao(
            len(r.ordem_visitados) + 1, medicao.grafo, r,
            artistas["animacao_visitados"], artistas["animacao_atual"],
            artistas["animacao_caminho"], artistas["animacao_contador"],
        )
        self.assertFalse(artistas["animacao_caminho"].get_visible())
        self.assertIn("nenhum caminho", artistas["animacao_contador"].get_text())

    def test_relogio_isola_calculo_de_apresentacao(self) -> None:
        """TI-10: amostras do relógio pertencem apenas à construção/busca."""
        c = configuracao(n=3, k=2)
        mapa = gerar_mapa(c)
        with patch.object(modulo_metricas, "time") as relogio:
            relogio.perf_counter_ns.side_effect = [100, 500, 600, 700]
            medicao = medir_construcao_prm(mapa, c)
            busca = modulo_metricas.medir_busca(medicao.grafo, "S", "G", "bfs")
            self.assertEqual(relogio.perf_counter_ns.call_count, 4)
        self.assertEqual(medicao.tempo_construcao_ns, 400)
        self.assertEqual(busca.tempo_execucao_ns, 100)
        with patch.object(modulo_metricas, "time") as relogio:
            figura = visualizar_busca(mapa, medicao.grafo, busca.resultado, busca)
            with tempfile.TemporaryDirectory() as tmp:
                exportar_execucao(c, mapa, medicao, {"bfs": busca}, tmp,
                                  formatos=("csv", "json"))
            self.assertEqual(relogio.perf_counter_ns.call_count, 0)
        self.assertEqual(busca.tempo_execucao_ns, 100)
        self.assertEqual(len(figura.axes), 1)

    def test_geometria_grafo_e_algoritmos(self) -> None:
        """TI-08/09: colisões e diferença entre arestas mínimas e custo."""
        c = configuracao(quantidade_obstaculos=3)
        mapa, medicao, buscas = executar(c)
        grafo = medicao.grafo
        validar_prm(grafo, mapa, c)
        self.assertTrue(all(ponto_livre(v.ponto, mapa.obstaculos, 100, 100)
                            for v in grafo.listar_vertices()))
        pares = set()
        for a in grafo.listar_arestas():
            par = frozenset((a.origem, a.destino))
            self.assertNotIn(par, pares)
            pares.add(par)
            self.assertNotEqual(a.origem, a.destino)
            self.assertEqual(grafo.obter_peso(a.destino, a.origem), a.peso)
            p = grafo.obter_vertice(a.origem).ponto
            q = grafo.obter_vertice(a.destino).ponto
            self.assertTrue(segmento_livre(p, q, mapa.obstaculos, 100, 100))
            self.assertAlmostEqual(a.peso, ((p.x-q.x)**2 + (p.y-q.y)**2)**0.5)
        for m in buscas.values():
            r = m.resultado
            self.assertTrue(all(grafo.possui_aresta(a, b)
                                for a, b in zip(r.caminho, r.caminho[1:])))
            self.assertEqual(r.quantidade_visitados, len(r.ordem_visitados))
            self.assertGreaterEqual(m.tempo_execucao_ns, 0)
        obstaculo = (Retangulo(4, 4, 2, 2),)
        for p, q, livre in (
            (Ponto(0, 3), Ponto(8, 3), True),
            (Ponto(5, 0), Ponto(5, 8), False),
            (Ponto(0, 0), Ponto(8, 8), False),
            (Ponto(0, 4), Ponto(8, 4), False),
            (Ponto(4, 0), Ponto(4, 8), False),
            (Ponto(0, 8), Ponto(8, 0), False),
        ):
            self.assertEqual(segmento_livre(p, q, obstaculo, 10, 10), livre)
        controlado = Grafo()
        for nome, p in (("S", Ponto(0, 0)), ("A", Ponto(0, 10)),
                        ("B", Ponto(3, 0)), ("C", Ponto(7, 0)),
                        ("G", Ponto(10, 0))):
            controlado.adicionar_vertice(nome, p)
        for a, b in (("S", "B"), ("S", "A"), ("B", "C"),
                     ("C", "G"), ("A", "G")):
            controlado.adicionar_aresta(a, b)
        antes = controlado.listar_arestas()
        resultados = medir_todas_buscas(controlado)
        self.assertEqual(controlado.listar_arestas(), antes)
        self.assertEqual(resultados["bfs"].resultado.caminho, ("S", "A", "G"))
        self.assertEqual(resultados["dijkstra"].resultado.caminho,
                         ("S", "B", "C", "G"))
        self.assertLess(resultados["bfs"].quantidade_arestas_caminho,
                        resultados["dijkstra"].quantidade_arestas_caminho)
        self.assertGreater(resultados["bfs"].distancia_total,
                           resultados["dijkstra"].distancia_total)
        self.assertTrue(resultados["dfs"].sucesso)
        self.assertEqual({k: m.resultado for k, m in resultados.items()},
                         {k: m.resultado for k, m in
                          medir_todas_buscas(controlado).items()})

    def test_visualizacao_e_animacao_sem_novas_buscas(self) -> None:
        """TI-12/13: artistas e progressão correspondem ao dado original."""
        c = configuracao()
        mapa, medicao, buscas = executar(c)
        grafo = medicao.grafo
        arestas_antes = grafo.listar_arestas()
        with patch("src.metricas.medir_busca", side_effect=AssertionError), \
             patch("src.metricas.medir_construcao_prm", side_effect=AssertionError):
            figuras = [visualizar_mapa(mapa), visualizar_prm(mapa, grafo)]
            figuras += [visualizar_busca(mapa, grafo, m.resultado, m)
                        for m in buscas.values()]
            figuras.append(visualizar_comparacao(mapa, grafo, buscas))
            animacao = animar_busca(mapa, grafo, buscas["bfs"].resultado)
        self.assertIsInstance(animacao, FuncAnimation)
        self.assertEqual(len(figuras[-1].axes), 3)
        for figura in figuras:
            for eixo in figura.axes:
                self.assertEqual(tuple(eixo.get_xlim()), (0, 100))
                self.assertEqual(tuple(eixo.get_ylim()), (0, 100))
                self.assertEqual(eixo.get_aspect(), 1.0)
                self.assertEqual(len(eixo.patches), len(mapa.obstaculos))
                self.assertIsNotNone(eixo.get_legend())
        for eixo in [figuras[1].axes[0], *[f.axes[0] for f in figuras[2:5]],
                     *figuras[-1].axes]:
            linhas = [x for x in eixo.collections if isinstance(x, LineCollection)]
            self.assertEqual(len(linhas), 1)
            self.assertEqual(len(linhas[0].get_segments()), grafo.quantidade_arestas())
        for chave, figura in zip(("bfs", "dfs", "dijkstra"), figuras[2:5]):
            r = buscas[chave].resultado
            linha = next(l for l in figura.axes[0].lines
                         if l.get_gid() == "caminho_busca")
            self.assertEqual(linha.get_color(), CORES[r.algoritmo])
            self.assertEqual(list(linha.get_xdata()),
                             [grafo.obter_vertice(v).ponto.x for v in r.caminho])
            self.assertEqual(list(linha.get_ydata()),
                             [grafo.obter_vertice(v).ponto.y for v in r.caminho])
        eixo = animacao.figura.axes[0]
        artistas = {x.get_gid(): x for x in [*eixo.collections, *eixo.lines,
                                             *eixo.texts] if x.get_gid()}
        r = buscas["bfs"].resultado
        dados = (grafo, r, artistas["animacao_visitados"],
                 artistas["animacao_atual"], artistas["animacao_caminho"],
                 artistas["animacao_contador"])
        atualizar_quadro_exploracao(1, *dados)
        self.assertIn("1/", artistas["animacao_contador"].get_text())
        self.assertEqual(tuple(artistas["animacao_atual"].get_offsets()[0]),
                         (mapa.origem.x, mapa.origem.y))
        atualizar_quadro_exploracao(len(r.ordem_visitados) + 1, *dados)
        self.assertTrue(artistas["animacao_caminho"].get_visible())
        self.assertEqual(len(artistas["animacao_caminho"].get_xdata()),
                         len(r.caminho))
        self.assertEqual(grafo.listar_arestas(), arestas_antes)

    def test_cli_menu_e_bloqueio(self) -> None:
        """TI-14/17: ajuda, buscas, EOF, menu e bloqueio por API/CLI."""
        ajuda = cli("--help")
        self.assertEqual(ajuda.returncode, 0)
        self.assertIn("--experiment", ajuda.stdout)
        base = ("--seed", "7", "--n", "3", "--k", "2", "--obstacles", "0")
        for algoritmo in ("bfs", "all"):
            processo = cli(*base, "--algorithm", algoritmo)
            self.assertEqual(processo.returncode, 0, processo.stderr)
            self.assertIn("PRM:", processo.stdout)
            self.assertIn("BFS", processo.stdout)
        self.assertNotEqual(cli(*base, "--algorithm", "invalido").returncode, 0)
        self.assertIn("bloqueados", cli("--interactive", *base,
                                       entrada="14\n0\n").stdout)
        self.assertEqual(cli("--interactive", *base, entrada="").returncode, 0)
        with patch("builtins.input", side_effect=KeyboardInterrupt):
            self.assertEqual(menu_interativo(Sessao(configuracao())), 0)
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            bloqueado = cli("--experiment", "--output", str(pasta))
            self.assertEqual(bloqueado.returncode, 1)
            self.assertIn("bloqueados", bloqueado.stdout)
            plano = cli("--experiment", "--dry-run", "--output", str(pasta))
            self.assertEqual(plano.returncode, 0, plano.stderr)
            self.assertFalse(list(pasta.iterdir()))
            rejeitado = cli("--experiment", "--development", "--n-values",
                           "50", "--output", str(pasta))
            self.assertNotEqual(rejeitado.returncode, 0)
            self.assertFalse(list(pasta.iterdir()))
            oficial = pasta / "experimentos_oficiais"
            processo = cli("--experiment", "--development", "--n-values",
                            "3", "--output", str(oficial))
            self.assertNotEqual(processo.returncode, 0)
            self.assertFalse(oficial.exists())
            with self.assertRaises(ValueError):
                executar_bateria_desenvolvimento(ConfiguracaoExperimento(
                    base=configuracao(n=3, k=2), valores_n=(50,), k=2,
                    diretorio_base=pasta,
                ))

    def test_menu_reusa_mapa_prm_e_exporta_sessao(self) -> None:
        """TI-14: menu real mantém cache, altera K e exporta só o estado atual."""
        import main as modulo_main

        with tempfile.TemporaryDirectory() as tmp:
            sessao = Sessao(configuracao(n=3, k=2, quantidade_obstaculos=0))
            entradas = iter(("5", "6", "7", "12", "13", "3", tmp,
                             "2", "k", "3", "12", "5", "0"))
            with patch("builtins.input", side_effect=lambda _: next(entradas)), \
                 patch.object(modulo_main, "gerar_mapa",
                              wraps=modulo_main.gerar_mapa) as gerar, \
                 patch.object(modulo_main, "medir_construcao_prm",
                              wraps=modulo_main.medir_construcao_prm) as construir, \
                 redirect_stdout(io.StringIO()) as saida, \
                 redirect_stderr(io.StringIO()) as erros:
                self.assertEqual(menu_interativo(sessao), 0)
            self.assertEqual(erros.getvalue(), "")
            self.assertEqual(gerar.call_count, 1)
            self.assertEqual(construir.call_count, 2)
            self.assertEqual(set(sessao.buscas), {"bfs"})
            self.assertIn("Configuração atualizada", saida.getvalue())
            self.assertEqual(len(list(Path(tmp).rglob("buscas.json"))), 1)
            self.assertEqual(len(list(Path(tmp).rglob("configuracao.json"))), 1)

    def test_bateria_reduzida_com_repeticoes(self) -> None:
        """TI-15: construção e busca repetidas sem duplicar o tempo do PRM."""
        with tempfile.TemporaryDirectory() as tmp:
            c = ConfiguracaoExperimento(
                base=configuracao(n=3, k=2, quantidade_obstaculos=0),
                valores_n=(3, 6), k=2, repeticoes_construcao=2,
                repeticoes_busca=2, diretorio_base=Path(tmp),
                formatos=frozenset(("csv", "json", "png")),
                identificador="ti12",
            )
            bateria = executar_bateria_desenvolvimento(c)
            self.assertEqual(bateria.estado, "concluida", bateria.falhas)
            self.assertEqual(len(bateria.execucoes), 4)
            self.assertEqual(len(consolidar_resultados(bateria)), 24)
            self.assertEqual({e.repeticao_construcao for e in bateria.execucoes},
                             {1, 2})
            self.assertTrue(all(set(e.buscas) == {1, 2} for e in bateria.execucoes))
            self.assertTrue(all(e.conecta_s_g is not None for e in bateria.execucoes))
            self.assertEqual(ler_json(bateria.arquivos["mapa.json"])["seed"], 7)
            self.assertEqual(len(ler_csv(bateria.arquivos["resultados_consolidados.csv"])),
                             24)
            self.assertEqual(estatisticas_construcao(bateria, 3).quantidade, 2)
            self.assertEqual(set(gerar_graficos_experimentais(bateria)),
                             {f"GEX-{n:02d}" for n in range(1, 9)})
            self.assertTrue(all((bateria.diretorio / "graficos" /
                                 f"GEX-{n:02d}.png").is_file()
                                for n in range(1, 9)))
            self.assertFalse((Path(tmp) / "experimentos_oficiais").exists())

    def test_falha_exportacao_e_backend_sem_janela(self) -> None:
        """TI-16: falha parcial preserva sessão e descreve arquivos úteis."""
        sessao = Sessao(configuracao(n=3, k=2))
        sessao.executar_busca("bfs")
        anterior = (sessao.mapa, sessao.medicao_prm, sessao.buscas["bfs"])
        with self.assertRaises(ValueError):
            sessao.atualizar_configuracao(k=100)
        self.assertEqual((sessao.mapa, sessao.medicao_prm,
                          sessao.buscas["bfs"]), anterior)
        with tempfile.TemporaryDirectory() as tmp:
            with patch("src.exportacao.exportar_mapa", side_effect=OSError("falha teste")):
                with self.assertRaises(ErroExportacao) as erro:
                    exportar_execucao(sessao.configuracao, sessao.mapa,
                                      sessao.medicao_prm, sessao.buscas, tmp,
                                      formatos="json")
            self.assertIn("configuracao.json", erro.exception.arquivos)
            self.assertTrue(erro.exception.arquivos["configuracao.json"].is_file())
            self.assertNotIn("mapa.json", erro.exception.arquivos)
            self.assertEqual((sessao.mapa, sessao.medicao_prm,
                              sessao.buscas["bfs"]), anterior)
        processo = cli("--seed", "7", "--n", "3", "--k", "2",
                       "--obstacles", "0", "--visualize")
        self.assertEqual(processo.returncode, 1)
        self.assertIn("não abre janelas", processo.stderr)


if __name__ == "__main__":
    unittest.main()
