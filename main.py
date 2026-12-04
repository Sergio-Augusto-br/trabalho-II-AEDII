"""CLI do simulador: coordena configuração, PRM, buscas e visualização."""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Sequence

from src.configuracao import Configuracao
from src.exportacao import DIRETORIO_PADRAO, exportar_execucao
from src.mapa import Mapa, gerar_mapa
from src.metricas import (
    MedicaoPRM, MetricasBusca, medir_busca, medir_construcao_prm,
    tempo_ns_para_ms,
)

ALGORITMOS = ("bfs", "dfs", "dijkstra")
CAMPOS_MAPA = (
    "largura", "altura", "seed", "quantidade_obstaculos",
    "dimensao_minima_obstaculos", "dimensao_maxima_obstaculos",
    "origem", "destino",
)


@dataclass
class Sessao:
    """Guarda dados da configuração vigente e invalida resultados derivados."""

    configuracao: Configuracao = field(default_factory=Configuracao)
    mapa: Mapa | None = None
    medicao_prm: MedicaoPRM | None = None
    buscas: dict[str, MetricasBusca] = field(default_factory=dict)

    def atualizar_configuracao(self, **mudancas: object) -> None:
        """Valida antes da troca; N/K preservam o mapa, demais campos não."""
        nova = replace(self.configuracao, **mudancas)
        if nova == self.configuracao:
            return
        mudou_mapa = any(
            getattr(nova, nome) != getattr(self.configuracao, nome)
            for nome in CAMPOS_MAPA
        )
        self.configuracao = nova
        if mudou_mapa:
            self.mapa = None
        self.medicao_prm = None
        self.buscas.clear()

    def garantir_mapa(self) -> Mapa:
        """Gera uma vez o mapa da configuração atual."""
        if self.mapa is None:
            self.mapa = gerar_mapa(self.configuracao)
        return self.mapa

    def regenerar_mapa(self) -> Mapa:
        """Refaz explicitamente o mapa e descarta o PRM e as buscas."""
        self.mapa = None
        self.medicao_prm = None
        self.buscas.clear()
        return self.garantir_mapa()

    def garantir_prm(self) -> MedicaoPRM:
        """Constrói e mede o PRM apenas se ainda não existe."""
        if self.medicao_prm is None:
            self.medicao_prm = medir_construcao_prm(
                self.garantir_mapa(), self.configuracao
            )
        return self.medicao_prm

    def reconstruir_prm(self) -> MedicaoPRM:
        """Refaz explicitamente o PRM, preservando o mapa."""
        self.medicao_prm = None
        self.buscas.clear()
        return self.garantir_prm()

    def executar_busca(self, algoritmo: str) -> MetricasBusca:
        """Mede uma busca uma vez sobre o grafo vigente."""
        if algoritmo not in ALGORITMOS:
            raise ValueError("Algoritmo deve ser bfs, dfs ou dijkstra.")
        if algoritmo not in self.buscas:
            self.buscas[algoritmo] = medir_busca(
                self.garantir_prm().grafo, "S", "G", algoritmo
            )
        return self.buscas[algoritmo]

    def executar_todas(self) -> dict[str, MetricasBusca]:
        """Executa as três buscas no mesmo grafo e reutiliza resultados."""
        return {nome: self.executar_busca(nome) for nome in ALGORITMOS}


def criar_parser() -> argparse.ArgumentParser:
    """Define parâmetros tipados; os padrões vêm de Configuracao."""
    parser = argparse.ArgumentParser(
        description="Simulador de caminhos com PRM, BFS, DFS e Dijkstra.",
        epilog=(
            "Exemplos: python main.py; python main.py --seed 7 --n 3 --k 4 "
            "--obstacles 0 --algorithm all --export; "
            "python main.py --algorithm bfs --visualize. "
            "Sem argumentos, abre o menu."
        ), allow_abbrev=False,
    )
    parser.add_argument("--seed", type=int, help="seed do mapa e PRM")
    parser.add_argument("--n", type=int, help="quantidade de amostras do PRM")
    parser.add_argument("--k", type=int, help="vizinhos candidatos por vértice")
    parser.add_argument("--start", nargs=2, type=float, metavar=("X", "Y"),
                        help="coordenadas da origem S")
    parser.add_argument("--goal", nargs=2, type=float, metavar=("X", "Y"),
                        help="coordenadas do destino G")
    parser.add_argument("--obstacles", type=int,
                        help="quantidade de obstáculos retangulares")
    parser.add_argument("--algorithm", choices=(*ALGORITMOS, "all"),
                        help="busca individual ou comparação das três")
    parser.add_argument("--visualize", action="store_true",
                        help="abrir figura da operação solicitada")
    parser.add_argument("--animate", choices=ALGORITMOS,
                        help="animar a ordem de exploração desta busca")
    parser.add_argument("--interactive", action="store_true",
                        help="abrir o menu com a configuração fornecida")
    parser.add_argument(
        "--export", nargs="?", const="all", choices=("png", "csv", "json", "all"),
        help="exportar PNG, CSV, JSON ou todos; sem valor, exporta todos",
    )
    parser.add_argument(
        "--output", type=Path,
        help="diretório base da exportação (padrão: resultados)",
    )
    parser.add_argument("--experiment", action="store_true",
                        help="planejar bateria; execução oficial bloqueada")
    parser.add_argument("--dry-run", action="store_true",
                        help="mostrar apenas o plano experimental, sem arquivos")
    parser.add_argument("--development", action="store_true",
                        help="executar somente bateria reduzida (N <= 12)")
    parser.add_argument("--n-values", nargs="+", type=int, metavar="N",
                        help="valores de N da bateria")
    parser.add_argument("--build-repetitions", type=int, default=1,
                        help="repetições de construção por N")
    parser.add_argument("--search-repetitions", type=int, default=1,
                        help="repetições das buscas por grafo")
    parser.add_argument("--batch-id", default="bateria",
                        help="identificador seguro da bateria")
    return parser


def _executar_argumentos_experimento(args: argparse.Namespace) -> int:
    """Roteia planejamento e desenvolvimento; não existe rota oficial."""
    from src.experimentos import (
        ALGORITMOS as ALGORITMOS_EXPERIMENTO,
        ConfiguracaoExperimento, VALORES_N_OFICIAIS,
        executar_bateria_desenvolvimento, planejar_experimentos,
        validar_configuracao_experimento,
    )

    if args.dry_run and args.development:
        raise ValueError("Escolha --dry-run ou --development.")
    if args.n is not None or args.interactive or args.visualize or args.animate:
        raise ValueError("--experiment não combina com --n, menu ou janela.")
    if not (args.dry_run or args.development):
        print("Experimentos oficiais permanecem bloqueados. "
              "Use --dry-run ou --development com N reduzido.")
        return 1
    if args.development and args.n_values is None:
        raise ValueError("--development exige --n-values explícitos e reduzidos.")
    mudancas = _mudancas_argumentos(args)
    mudancas.pop("n", None)
    mudancas.pop("k", None)
    base = replace(Configuracao(), **mudancas)
    valores = tuple(args.n_values) if args.n_values is not None else VALORES_N_OFICIAIS
    formato = args.export or "all"
    formatos = (frozenset(("json", "csv", "png")) if formato == "all"
                else frozenset((formato,)))
    configuracao = ConfiguracaoExperimento(
        base=base, valores_n=valores, k=args.k if args.k is not None else base.k,
        algoritmos=(ALGORITMOS_EXPERIMENTO if args.algorithm in (None, "all")
                    else (args.algorithm,)),
        repeticoes_construcao=args.build_repetitions,
        repeticoes_busca=args.search_repetitions,
        diretorio_base=args.output or DIRETORIO_PADRAO,
        formatos=formatos, identificador=args.batch_id,
    )
    if args.development:
        validar_configuracao_experimento(configuracao, desenvolvimento=True)
    plano = planejar_experimentos(configuracao)
    print(f"Bateria: {configuracao.identificador} | N: {list(plano.valores_n)} "
          f"| K: {configuracao.k} | seed: {base.seed}")
    print(f"Previstos: {plano.mapas} mapa, {plano.grafos} PRMs, "
          f"{plano.buscas} buscas. Construções/N: {plano.repeticoes_construcao}; "
          f"buscas/grafo: {plano.repeticoes_busca}.")
    if args.dry_run:
        print("Planejamento somente: nenhum mapa, PRM, busca ou arquivo gerado.")
        return 0
    resultado = executar_bateria_desenvolvimento(configuracao)
    print(f"Desenvolvimento: {resultado.estado}; "
          f"{len(resultado.execucoes)} PRMs; "
          f"{sum(len(v) for e in resultado.execucoes for v in e.buscas.values())} "
          f"buscas; {len(resultado.falhas)} falhas operacionais.")
    print(f"Arquivos em: {resultado.diretorio}")
    return 0 if resultado.estado == "concluida" else 1


def _mudancas_argumentos(args: argparse.Namespace) -> dict[str, object]:
    campos = {"seed": "seed", "n": "n", "k": "k",
              "obstacles": "quantidade_obstaculos",
              "start": "origem", "goal": "destino"}
    return {campo: tuple(valor) if nome in ("start", "goal") else valor
            for nome, campo in campos.items()
            if (valor := getattr(args, nome)) is not None}


def resumo_sessao(sessao: Sessao) -> str:
    """Formata configuração e métricas estruturais sem medir novamente."""
    c = sessao.configuracao
    linhas = [
        f"Seed: {c.seed} | Obstáculos: {c.quantidade_obstaculos} | "
        f"S: ({c.origem.x:g}, {c.origem.y:g}) | "
        f"G: ({c.destino.x:g}, {c.destino.y:g}) | N: {c.n} | K: {c.k}"
    ]
    if sessao.mapa is not None:
        linhas.append(f"Mapa: {len(sessao.mapa.obstaculos)} obstáculos gerados")
    if sessao.medicao_prm is not None:
        m = sessao.medicao_prm.metricas_grafo
        linhas.append(
            f"PRM: V={m.quantidade_vertices} | E={m.quantidade_arestas} | "
            f"Grau médio={m.grau_medio:.2f} | Construção="
            f"{tempo_ns_para_ms(sessao.medicao_prm.tempo_construcao_ns):.3f} ms"
        )
    return "\n".join(linhas)


def tabela_buscas(buscas: dict[str, MetricasBusca]) -> str:
    """Mostra contagens e tempos reais; distância ausente aparece como N/D."""
    linhas = [
        f"{'Algoritmo':<11} {'Resultado':<16} {'Visitados':>9} "
        f"{'Vértices':>8} {'Arestas':>7} {'Distância':>11} {'Tempo (ms)':>11}"
    ]
    for nome in ALGORITMOS:
        if nome not in buscas:
            continue
        m = buscas[nome]
        distancia = (
            f"{m.distancia_total:.3f}"
            if m.distancia_total is not None else "N/D"
        )
        resultado = "Encontrado" if m.sucesso else "Não encontrado"
        linhas.append(
            f"{m.algoritmo:<11} {resultado:<16} {m.quantidade_visitados:>9} "
            f"{m.quantidade_vertices_caminho:>8} "
            f"{m.quantidade_arestas_caminho:>7} {distancia:>11} "
            f"{tempo_ns_para_ms(m.tempo_execucao_ns):>11.3f}"
        )
    return "\n".join(linhas)


def _verificar_backend_grafico() -> None:
    """Recusa backends sem janela antes de importar pyplot."""
    import matplotlib

    backend = str(matplotlib.get_backend()).lower()
    sem_janela = {"agg", "pdf", "ps", "svg", "cairo", "template"}
    if backend in sem_janela or "inline" in backend:
        raise RuntimeError(
            f"O backend Matplotlib '{backend}' não abre janelas. "
            "Configure um backend gráfico antes de iniciar a CLI."
        )


def exibir_figuras(
    sessao: Sessao, alvos: Sequence[str], animar: str | None = None
) -> None:
    """Mostra figuras sob demanda, mantém animações vivas e fecha as figuras."""
    _verificar_backend_grafico()
    try:
        from matplotlib import pyplot as plt
    except (ImportError, RuntimeError, OSError) as erro:
        raise RuntimeError(
            f"Não foi possível iniciar a janela gráfica: {erro}"
        ) from erro
    from src.visualizacao import (
        animar_busca, visualizar_busca, visualizar_comparacao,
        visualizar_mapa, visualizar_prm,
    )

    figuras = []
    animacoes = []
    try:
        for alvo in alvos:
            if alvo == "mapa":
                figuras.append(visualizar_mapa(sessao.garantir_mapa()))
            elif alvo == "prm":
                figuras.append(visualizar_prm(
                    sessao.garantir_mapa(), sessao.garantir_prm().grafo,
                    configuracao=sessao.configuracao,
                ))
            elif alvo == "comparacao":
                figuras.append(visualizar_comparacao(
                    sessao.garantir_mapa(), sessao.garantir_prm().grafo,
                    sessao.executar_todas(), configuracao=sessao.configuracao,
                ))
            elif alvo in ALGORITMOS:
                metrica = sessao.executar_busca(alvo)
                figuras.append(visualizar_busca(
                    sessao.garantir_mapa(), sessao.garantir_prm().grafo,
                    metrica.resultado, metrica,
                ))
            else:
                raise ValueError(f"Visualização desconhecida: {alvo}.")
        if animar is not None:
            metrica = sessao.executar_busca(animar)
            animacao = animar_busca(
                sessao.garantir_mapa(), sessao.garantir_prm().grafo,
                metrica.resultado,
            )
            animacoes.append(animacao)
            figuras.append(animacao.figura)
        try:
            plt.show()
        except Exception as erro:
            raise RuntimeError(
                f"Falha ao abrir janela gráfica ({type(erro).__name__}): {erro}"
            ) from erro
    finally:
        for figura in figuras:
            plt.close(figura)


def exportar_sessao(
    sessao: Sessao, formato: str = "all",
    diretorio_base: str | Path = DIRETORIO_PADRAO,
) -> dict[str, Path]:
    """Exporta apenas dados presentes na sessão, sem criar PRM ou novas buscas."""
    if sessao.mapa is None:
        raise ValueError("Gere o mapa antes de exportar.")
    if sessao.medicao_prm is None:
        raise ValueError("Construa o PRM antes de exportar.")
    resultado = exportar_execucao(
        sessao.configuracao, sessao.mapa, sessao.medicao_prm,
        sessao.buscas, diretorio_base, formato,
    )
    return resultado.arquivos


def _exportar_menu(sessao: Sessao) -> None:
    """Seleciona formato e pasta sem preencher dados ausentes implicitamente."""
    print("Exportar: 1 PNG | 2 CSV | 3 JSON | 4 Todos | 0 Voltar")
    escolha = input("Formato: ").strip()
    if escolha == "0":
        return
    formatos = {"1": "png", "2": "csv", "3": "json", "4": "all"}
    if escolha not in formatos:
        raise ValueError("Formato inválido. Escolha 1, 2, 3, 4 ou 0.")
    texto = input(f"Diretório base [{DIRETORIO_PADRAO}]: ").strip()
    pasta = Path(texto) if texto else DIRETORIO_PADRAO
    arquivos = exportar_sessao(sessao, formatos[escolha], pasta)
    print("Arquivos exportados:")
    for caminho in arquivos.values():
        print(f"  {caminho}")


def _alterar_configuracao_menu(sessao: Sessao) -> None:
    """Lê uma alteração por vez e a valida sem perder estado em caso de erro."""
    print("Campos: seed, n, k, obstacles, start, goal. Enter cancela.")
    campo = input("Campo: ").strip().lower()
    if not campo:
        return
    campos = {"seed": ("seed", int), "n": ("n", int),
              "k": ("k", int), "obstacles": ("quantidade_obstaculos", int)}
    if campo in campos:
        nome, conversor = campos[campo]
        texto = input("Novo valor: ").strip()
        if texto:
            sessao.atualizar_configuracao(**{nome: conversor(texto)})
    elif campo in ("start", "goal"):
        texto = input("Coordenadas X Y: ").strip()
        if texto:
            partes = texto.split()
            if len(partes) != 2:
                raise ValueError("Informe exatamente X e Y.")
            nome = "origem" if campo == "start" else "destino"
            sessao.atualizar_configuracao(
                **{nome: (float(partes[0]), float(partes[1]))}
            )
    else:
        raise ValueError("Campo desconhecido.")
    print("Configuração atualizada.")


def menu_interativo(sessao: Sessao) -> int:
    """Menu textual; buscas obtêm automaticamente mapa e PRM ausentes."""
    opcoes = (
        "1 Configuração | 2 Alterar configuração | 3 Gerar mapa\n"
        "4 Construir PRM | 5 BFS | 6 DFS | 7 Dijkstra | 8 Comparar\n"
        "9 Visualizar mapa e PRM | 10 Visualizar buscas | 11 Animar busca\n"
        "12 Exibir métricas | 13 Exportar sessão | 14 Experimentos oficiais "
        "(bloqueados) | 0 Sair"
    )
    while True:
        try:
            print("\n" + opcoes)
            opcao = input("Opção: ").strip()
            if opcao == "0":
                print("Encerrado.")
                return 0
            if opcao == "1":
                print(resumo_sessao(sessao))
            elif opcao == "2":
                _alterar_configuracao_menu(sessao)
            elif opcao == "3":
                sessao.regenerar_mapa()
                print(resumo_sessao(sessao))
            elif opcao == "4":
                sessao.reconstruir_prm()
                print(resumo_sessao(sessao))
            elif opcao in ("5", "6", "7"):
                sessao.executar_busca(ALGORITMOS[int(opcao) - 5])
                print(resumo_sessao(sessao))
                print(tabela_buscas(sessao.buscas))
            elif opcao == "8":
                sessao.executar_todas()
                print(resumo_sessao(sessao))
                print(tabela_buscas(sessao.buscas))
            elif opcao == "9":
                exibir_figuras(sessao, ("mapa", "prm"))
            elif opcao == "10":
                if not sessao.buscas:
                    print("Execute uma busca antes de visualizar resultados.")
                else:
                    alvos = (
                        ("comparacao",) if len(sessao.buscas) == 3
                        else tuple(sessao.buscas)
                    )
                    exibir_figuras(sessao, alvos)
            elif opcao == "11":
                algoritmo = input("Algoritmo (bfs/dfs/dijkstra): ").strip().lower()
                if algoritmo not in ALGORITMOS:
                    raise ValueError("Escolha bfs, dfs ou dijkstra.")
                exibir_figuras(sessao, (), animar=algoritmo)
            elif opcao == "12":
                print(resumo_sessao(sessao))
                print(tabela_buscas(sessao.buscas) if sessao.buscas
                      else "Nenhuma busca executada nesta configuração.")
            elif opcao == "13":
                _exportar_menu(sessao)
            elif opcao == "14":
                print("Experimentos oficiais permanecem bloqueados. "
                      "Use a CLI com --experiment --dry-run para planejar.")
            else:
                print("Opção inválida. Escolha um número do menu.")
        except (EOFError, KeyboardInterrupt):
            print("\nEncerrado.")
            return 0
        except (ValueError, TypeError, RuntimeError, KeyError, OSError) as erro:
            print(f"Erro: {erro}", file=sys.stderr)


def main(argv: Sequence[str] | None = None) -> int:
    """Executa argumentos ou menu e retorna código de saída ao terminal."""
    parser = criar_parser()
    args = parser.parse_args(argv)
    if not args.experiment and (
        args.dry_run or args.development or args.n_values is not None
        or args.build_repetitions != 1 or args.search_repetitions != 1
        or args.batch_id != "bateria"
    ):
        parser.error("Opções de bateria exigem --experiment.")
    if args.experiment:
        try:
            return _executar_argumentos_experimento(args)
        except (ValueError, TypeError, RuntimeError, OSError) as erro:
            print(f"Erro: {erro}", file=sys.stderr)
            return 1
    if args.animate and args.algorithm not in (None, "all", args.animate):
        parser.error("--animate exige --algorithm igual à busca animada ou all.")
    if args.output is not None and args.export is None:
        parser.error("--output exige --export.")
    if args.interactive and (
        args.algorithm or args.visualize or args.animate or args.export
        or args.output is not None
    ):
        parser.error("--interactive não combina com opções de execução ou janela.")
    try:
        sessao = Sessao()
        sessao.atualizar_configuracao(**_mudancas_argumentos(args))
        if args.interactive or not list(argv if argv is not None else sys.argv[1:]):
            return menu_interativo(sessao)
        sessao.garantir_prm()
        if args.algorithm == "all":
            sessao.executar_todas()
        elif args.algorithm:
            sessao.executar_busca(args.algorithm)
        if args.animate:
            sessao.executar_busca(args.animate)
        print(resumo_sessao(sessao))
        if sessao.buscas:
            print(tabela_buscas(sessao.buscas))
        if args.export is not None:
            arquivos = exportar_sessao(
                sessao, args.export, args.output or DIRETORIO_PADRAO
            )
            print("Arquivos exportados:")
            for caminho in arquivos.values():
                print(f"  {caminho}")
        if args.visualize or args.animate:
            alvos = ("comparacao",) if args.algorithm == "all" else (
                (args.algorithm,) if args.algorithm else ("mapa", "prm")
            )
            exibir_figuras(sessao, alvos if args.visualize else (), args.animate)
        return 0
    except (ValueError, TypeError, RuntimeError, KeyError, OSError) as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 1
    except (EOFError, KeyboardInterrupt):
        print("\nEncerrado.", file=sys.stderr)
        return 130
    except Exception as erro:
        print(f"Erro inesperado ({type(erro).__name__}): {erro}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
