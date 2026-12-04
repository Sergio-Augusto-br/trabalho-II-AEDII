"""Testes da orquestração da CLI com casos pequenos de desenvolvimento."""

import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import matplotlib

matplotlib.use("Agg")

import main
from src.configuracao import Configuracao


ARGUMENTOS_PEQUENOS = ["--seed", "7", "--n", "3", "--k", "4",
                       "--obstacles", "0"]


def executar(argumentos):
    saida, erros = io.StringIO(), io.StringIO()
    with redirect_stdout(saida), redirect_stderr(erros):
        codigo = main.main(argumentos)
    return codigo, saida.getvalue(), erros.getvalue()


class TestArgumentos(unittest.TestCase):
    def test_ajuda_nao_gera_mapa(self):
        with patch.object(main, "gerar_mapa") as gerar, redirect_stdout(io.StringIO()) as saida:
            with self.assertRaises(SystemExit) as encerramento:
                main.main(["--help"])
        self.assertEqual(encerramento.exception.code, 0)
        self.assertIn("--animate", saida.getvalue())
        self.assertIn("Exemplos", saida.getvalue())
        gerar.assert_not_called()

    def test_padroes_vem_de_configuracao(self):
        parser = main.criar_parser()
        args = parser.parse_args([])
        sessao = main.Sessao()
        self.assertEqual(main._mudancas_argumentos(args), {})
        self.assertEqual(sessao.configuracao, Configuracao())

    def test_parametros_validos_e_coordenadas(self):
        codigo, saida, erros = executar(ARGUMENTOS_PEQUENOS + [
            "--start", "10", "10", "--goal", "80", "50", "--algorithm", "bfs"
        ])
        self.assertEqual((codigo, erros), (0, ""))
        self.assertIn("S: (10, 10)", saida)
        self.assertIn("G: (80, 50)", saida)
        self.assertIn("BFS", saida)

    def test_seed_n_k_e_coordenadas_invalidas(self):
        casos = [
            (["--seed", "abc"], 2), (["--n", "0"], 1),
            (["--k", "0"], 1), (["--n", "3", "--k", "5"], 1),
            (["--start", "101", "1"], 1),
            (["--start", "5", "5", "--goal", "5", "5"], 1),
            (["--obstacles", "-1"], 1),
        ]
        for argumentos, esperado in casos:
            with self.subTest(argumentos=argumentos):
                if esperado == 2:
                    with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as encerramento:
                        main.main(argumentos)
                    self.assertEqual(encerramento.exception.code, 2)
                else:
                    codigo, _, erros = executar(argumentos)
                    self.assertEqual(codigo, 1)
                    self.assertIn("Erro:", erros)

    def test_opcoes_incompativeis_e_algoritmo_desconhecido(self):
        for argumentos in (
            ["--algorithm", "bfs", "--animate", "dfs"],
            ["--interactive", "--algorithm", "all"],
            ["--algorithm", "astar"],
        ):
            with self.subTest(argumentos=argumentos):
                with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as encerramento:
                    main.main(argumentos)
                self.assertEqual(encerramento.exception.code, 2)


class TestSessao(unittest.TestCase):
    def setUp(self):
        self.sessao = main.Sessao(Configuracao(seed=7, n=3, k=4,
                                               quantidade_obstaculos=0))

    def test_mapa_prm_e_buscas_sao_reutilizados(self):
        with patch.object(main, "gerar_mapa", wraps=main.gerar_mapa) as gerar, patch.object(
            main, "medir_construcao_prm", wraps=main.medir_construcao_prm
        ) as construir, patch.object(main, "medir_busca", wraps=main.medir_busca) as buscar:
            bfs = self.sessao.executar_busca("bfs")
            grafo = self.sessao.medicao_prm.grafo
            self.assertIs(bfs, self.sessao.executar_busca("bfs"))
            self.sessao.executar_todas()
            self.assertIs(grafo, self.sessao.medicao_prm.grafo)
            self.assertEqual((gerar.call_count, construir.call_count, buscar.call_count),
                             (1, 1, 3))

    def test_n_e_k_preservam_mapa_e_invalidam_derivados(self):
        self.sessao.executar_todas()
        mapa = self.sessao.mapa
        self.sessao.atualizar_configuracao(n=4)
        self.assertIs(self.sessao.mapa, mapa)
        self.assertIsNone(self.sessao.medicao_prm)
        self.assertEqual(self.sessao.buscas, {})
        self.sessao.executar_busca("dfs")
        self.sessao.atualizar_configuracao(k=3)
        self.assertIs(self.sessao.mapa, mapa)
        self.assertIsNone(self.sessao.medicao_prm)

    def test_seed_extremos_obstaculos_invalidam_tudo(self):
        for mudanca in ({"seed": 8}, {"origem": (10, 10)},
                        {"destino": (80, 80)}, {"quantidade_obstaculos": 1}):
            with self.subTest(mudanca=mudanca):
                self.sessao.executar_busca("bfs")
                self.sessao.atualizar_configuracao(**mudanca)
                self.assertIsNone(self.sessao.mapa)
                self.assertIsNone(self.sessao.medicao_prm)
                self.assertEqual(self.sessao.buscas, {})

    def test_mudanca_invalida_preserva_estado(self):
        self.sessao.executar_busca("bfs")
        anterior = (self.sessao.configuracao, self.sessao.mapa,
                    self.sessao.medicao_prm, dict(self.sessao.buscas))
        with self.assertRaises(ValueError):
            self.sessao.atualizar_configuracao(k=100)
        self.assertEqual((self.sessao.configuracao, self.sessao.mapa,
                          self.sessao.medicao_prm, self.sessao.buscas), anterior)

    def test_regeneracao_e_reconstrucao_explicitas(self):
        self.sessao.executar_busca("bfs")
        mapa = self.sessao.mapa
        self.sessao.reconstruir_prm()
        self.assertIs(self.sessao.mapa, mapa)
        self.assertEqual(self.sessao.buscas, {})
        self.assertEqual(self.sessao.regenerar_mapa(), mapa)
        self.assertIsNone(self.sessao.medicao_prm)

    def test_reprodutibilidade_da_ordem_de_operacoes(self):
        primeira = self.sessao.executar_todas()
        segunda = main.Sessao(self.sessao.configuracao)
        segunda.executar_busca("dijkstra")
        segunda.executar_busca("dfs")
        segunda.executar_busca("bfs")
        self.assertEqual(self.sessao.mapa, segunda.mapa)
        self.assertEqual(self.sessao.medicao_prm.grafo.listar_arestas(),
                         segunda.medicao_prm.grafo.listar_arestas())
        for nome in main.ALGORITMOS:
            self.assertEqual(primeira[nome].resultado, segunda.buscas[nome].resultado)


class TestFluxos(unittest.TestCase):
    def test_tres_algoritmos_e_metricas_sem_janela(self):
        with patch.object(main, "gerar_mapa", wraps=main.gerar_mapa) as gerar, patch.object(
            main, "medir_construcao_prm", wraps=main.medir_construcao_prm
        ) as construir, patch.object(main, "exibir_figuras") as exibir:
            codigo, saida, erros = executar(ARGUMENTOS_PEQUENOS + ["--algorithm", "all"])
        self.assertEqual((codigo, erros), (0, ""))
        self.assertEqual((gerar.call_count, construir.call_count), (1, 1))
        exibir.assert_not_called()
        for termo in ("Seed: 7", "Obstáculos: 0", "V=5", "Grau médio",
                      "Construção", "BFS", "DFS", "Dijkstra", "Tempo (ms)"):
            self.assertIn(termo, saida)

    def test_algoritmos_isolados(self):
        for nome in main.ALGORITMOS:
            with self.subTest(nome=nome):
                codigo, saida, _ = executar(ARGUMENTOS_PEQUENOS + ["--algorithm", nome])
                self.assertEqual(codigo, 0)
                self.assertIn(nome.lower(), saida.lower())
                self.assertEqual(len(saida.splitlines()), 5)

    def test_sem_solucao_mostra_nd(self):
        sessao = main.Sessao(Configuracao(n=1, k=1, quantidade_obstaculos=0))
        from src.grafo import Grafo
        from src.geometria import Ponto
        from src.metricas import MedicaoPRM, calcular_metricas_grafo
        grafo = Grafo()
        grafo.adicionar_vertice("S", Ponto(5, 5))
        grafo.adicionar_vertice("G", Ponto(95, 95))
        sessao.medicao_prm = MedicaoPRM(grafo, 1, calcular_metricas_grafo(grafo))
        sessao.executar_todas()
        texto = main.tabela_buscas(sessao.buscas)
        self.assertEqual(texto.count("Não encontrado"), 3)
        self.assertEqual(texto.count("N/D"), 3)

    def test_backend_sem_janela_e_erro_operacional(self):
        codigo, _, erros = executar(ARGUMENTOS_PEQUENOS + ["--visualize"])
        self.assertEqual(codigo, 1)
        self.assertIn("não abre janelas", erros)
        self.assertNotIn("Traceback", erros)

    def test_encaminhamento_visual_e_fechamento(self):
        sessao = main.Sessao(Configuracao(seed=7, n=3, k=4,
                                           quantidade_obstaculos=0))
        sessao.executar_todas()
        with patch.object(main, "_verificar_backend_grafico"), patch(
            "src.visualizacao.visualizar_comparacao"
        ) as comparacao, patch("matplotlib.pyplot.show") as mostrar, patch(
            "matplotlib.pyplot.close"
        ) as fechar:
            figura = object()
            comparacao.return_value = figura
            main.exibir_figuras(sessao, ("comparacao",))
        comparacao.assert_called_once()
        self.assertIs(comparacao.call_args.args[0], sessao.mapa)
        self.assertIs(comparacao.call_args.args[1], sessao.medicao_prm.grafo)
        self.assertEqual(comparacao.call_args.args[2], sessao.buscas)
        mostrar.assert_called_once()
        fechar.assert_called_once_with(figura)

    def test_animacao_reutiliza_busca_e_mantem_referencia(self):
        sessao = main.Sessao(Configuracao(seed=7, n=3, k=4,
                                           quantidade_obstaculos=0))
        sessao.executar_busca("bfs")
        with patch.object(main, "_verificar_backend_grafico"), patch.object(
            main, "medir_busca", wraps=main.medir_busca
        ) as buscar, patch("src.visualizacao.animar_busca") as animar, patch(
            "matplotlib.pyplot.show"
        ) as mostrar, patch("matplotlib.pyplot.close") as fechar:
            figura = object()
            animar.return_value.figura = figura
            main.exibir_figuras(sessao, (), animar="bfs")
        buscar.assert_not_called()
        self.assertIs(animar.call_args.args[2], sessao.buscas["bfs"].resultado)
        mostrar.assert_called_once()
        fechar.assert_called_once_with(figura)

    def test_argumentos_encaminham_busca_visualizacao_e_animacao(self):
        with patch.object(main, "exibir_figuras") as exibir:
            codigo, _, erros = executar(ARGUMENTOS_PEQUENOS + [
                "--algorithm", "all", "--visualize", "--animate", "bfs"
            ])
        self.assertEqual((codigo, erros), (0, ""))
        sessao = exibir.call_args.args[0]
        self.assertEqual(set(sessao.buscas), set(main.ALGORITMOS))
        self.assertEqual(exibir.call_args.args[1:], (("comparacao",), "bfs"))

    def test_visualizar_sem_busca_mostra_mapa_e_prm(self):
        with patch.object(main, "exibir_figuras") as exibir:
            codigo, _, _ = executar(ARGUMENTOS_PEQUENOS + ["--visualize"])
        self.assertEqual(codigo, 0)
        self.assertEqual(exibir.call_args.args[1:], (("mapa", "prm"), None))
        self.assertEqual(exibir.call_args.args[0].buscas, {})

    def test_falha_na_janela_fecha_figura(self):
        sessao = main.Sessao(Configuracao(seed=7, n=3, k=4,
                                           quantidade_obstaculos=0))
        with patch.object(main, "_verificar_backend_grafico"), patch(
            "src.visualizacao.visualizar_mapa"
        ) as visualizar, patch("matplotlib.pyplot.show",
                              side_effect=OSError("display indisponível")), patch(
            "matplotlib.pyplot.close"
        ) as fechar:
            figura = object()
            visualizar.return_value = figura
            with self.assertRaisesRegex(RuntimeError, "Falha ao abrir janela"):
                main.exibir_figuras(sessao, ("mapa",))
        fechar.assert_called_once_with(figura)


class TestMenu(unittest.TestCase):
    def test_abertura_opcao_invalida_saida_e_eof(self):
        with patch("builtins.input", side_effect=["x", "1", "0"]), redirect_stdout(
            io.StringIO()
        ) as saida:
            self.assertEqual(main.main([]), 0)
        self.assertIn("Opção inválida", saida.getvalue())
        self.assertIn("Seed:", saida.getvalue())
        with patch("builtins.input", side_effect=EOFError), redirect_stdout(io.StringIO()):
            self.assertEqual(main.main([]), 0)
        with patch("builtins.input", side_effect=KeyboardInterrupt), redirect_stdout(io.StringIO()):
            self.assertEqual(main.main([]), 0)

    def test_alteracao_buscas_metricas_e_reuso_no_menu(self):
        entradas = ["2", "seed", "7", "2", "k", "4", "2", "n", "3",
                    "2", "obstacles", "0", "5", "6", "8", "12", "0"]
        with patch("builtins.input", side_effect=entradas), redirect_stdout(
            io.StringIO()
        ) as saida, patch.object(main, "medir_construcao_prm",
                               wraps=main.medir_construcao_prm) as construir:
            self.assertEqual(main.main([]), 0)
        self.assertEqual(construir.call_count, 1)
        self.assertIn("Seed: 7", saida.getvalue())
        self.assertIn("Dijkstra", saida.getvalue())


class TestExportacaoCLI(unittest.TestCase):
    def test_argumentos_exportacao_e_combinacoes_invalidas(self):
        parser = main.criar_parser()
        self.assertEqual(parser.parse_args(["--export"]).export, "all")
        for formato in ("png", "csv", "json", "all"):
            self.assertEqual(parser.parse_args(["--export", formato]).export,
                             formato)
        for argumentos in (["--export", "gif"], ["--output", "saida"],
                           ["--interactive", "--export", "png"]):
            with self.subTest(argumentos=argumentos), redirect_stderr(
                io.StringIO()
            ), self.assertRaises(SystemExit) as encerramento:
                main.main(argumentos)
            self.assertEqual(encerramento.exception.code, 2)

    def test_cli_json_csv_e_output_reais_sem_janela(self):
        with tempfile.TemporaryDirectory() as temporario:
            for formato, esperado in (("json", "grafo.json"),
                                      ("csv", "metricas.csv")):
                with self.subTest(formato=formato), patch.object(
                    main, "exibir_figuras"
                ) as exibir:
                    codigo, saida, erros = executar(
                        ARGUMENTOS_PEQUENOS + [
                            "--algorithm", "all", "--export", formato,
                            "--output", temporario,
                        ]
                    )
                self.assertEqual((codigo, erros), (0, ""))
                self.assertIn(esperado, saida)
                exibir.assert_not_called()
            diretorios = list((Path(temporario) / "desenvolvimento"
                               / "seed_7" / "N_3_K_4").iterdir())
            self.assertEqual(len(diretorios), 2)

    def test_cli_png_e_all_encaminham_formato_sem_reexecutar(self):
        for argumentos, formato in ((["--export", "png"], "png"),
                                    (["--export"], "all"),
                                    (["--export", "all"], "all")):
            with self.subTest(argumentos=argumentos), patch.object(
                main, "exportar_execucao"
            ) as exportar, patch.object(main, "exibir_figuras") as exibir:
                exportar.return_value.arquivos = {}
                codigo, _, erros = executar(
                    ARGUMENTOS_PEQUENOS + ["--algorithm", "bfs"] + argumentos
                )
            self.assertEqual((codigo, erros), (0, ""))
            self.assertEqual(exportar.call_args.args[-1], formato)
            self.assertEqual(set(exportar.call_args.args[3]), {"bfs"})
            exibir.assert_not_called()

    def test_menu_exporta_estado_existente_sem_nova_busca(self):
        sessao = main.Sessao(Configuracao(seed=7, n=3, k=4,
                                           quantidade_obstaculos=0))
        sessao.executar_busca("bfs")
        with tempfile.TemporaryDirectory() as temporario, patch(
            "builtins.input", side_effect=["13", "3", temporario, "0"]
        ), redirect_stdout(io.StringIO()) as saida, patch.object(
            main, "medir_construcao_prm"
        ) as construir, patch.object(main, "medir_busca") as buscar:
            self.assertEqual(main.menu_interativo(sessao), 0)
            self.assertIn("buscas.json", saida.getvalue())
        construir.assert_not_called()
        buscar.assert_not_called()

    def test_sessao_incompleta_ou_invalidada_nao_exporta(self):
        sessao = main.Sessao(Configuracao(seed=7, n=3, k=4,
                                           quantidade_obstaculos=0))
        with self.assertRaisesRegex(ValueError, "Gere o mapa"):
            main.exportar_sessao(sessao, "json")
        sessao.garantir_mapa()
        with self.assertRaisesRegex(ValueError, "Construa o PRM"):
            main.exportar_sessao(sessao, "json")
        sessao.executar_busca("bfs")
        sessao.atualizar_configuracao(seed=8)
        with self.assertRaisesRegex(ValueError, "Gere o mapa"):
            main.exportar_sessao(sessao, "json")


if __name__ == "__main__":
    unittest.main()
