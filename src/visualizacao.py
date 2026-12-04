"""Figuras espaciais e animação da exploração de resultados já calculados.

Este módulo consulta o mapa, o grafo e os resultados recebidos. Não constrói
PRM, não executa buscas, não mede tempo e não abre janelas automaticamente.
"""

from collections.abc import Mapping
from math import isfinite

import numpy as np
from matplotlib import pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.axes import Axes
from matplotlib.collections import LineCollection, PathCollection
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.text import Text

from .buscas import ResultadoBusca
from .configuracao import Configuracao
from .grafo import Grafo
from .mapa import Mapa
from .metricas import (
    MetricasBusca,
    calcular_metricas_busca,
    calcular_metricas_grafo,
    tempo_ns_para_ms,
)


CORES = {
    "livre": "#F8FAFC",
    "obstaculo": "#1E293B",
    "aresta": "#94A3B8",
    "vertice": "#64748B",
    "visitado": "#EAB308",
    "origem": "#DC2626",
    "destino": "#16A34A",
    "BFS": "#2563EB",
    "DFS": "#9333EA",
    "Dijkstra": "#0D9488",
}


def _validar_tamanho(tamanho_figura: tuple[float, float]) -> None:
    """Exige largura e altura positivas para uma figura legível."""
    if (
        not isinstance(tamanho_figura, tuple)
        or len(tamanho_figura) != 2
        or any(
            isinstance(valor, bool)
            or not isinstance(valor, (int, float))
            or not isfinite(valor)
            or valor <= 0
            for valor in tamanho_figura
        )
    ):
        raise ValueError("tamanho_figura deve conter duas dimensões positivas.")


def _validar_mapa_grafo(mapa: Mapa, grafo: Grafo) -> None:
    """Evita combinar um mapa com extremos de outro grafo."""
    if not isinstance(mapa, Mapa) or not isinstance(grafo, Grafo):
        raise TypeError("São necessários um Mapa e um Grafo.")
    if (
        not grafo.possui_vertice("S")
        or not grafo.possui_vertice("G")
        or grafo.obter_vertice("S").ponto != mapa.origem
        or grafo.obter_vertice("G").ponto != mapa.destino
    ):
        raise ValueError("Os vértices S e G devem coincidir com o mapa.")


def _validar_resultado(grafo: Grafo, resultado: ResultadoBusca) -> None:
    """Confere os IDs e as arestas do caminho antes de desenhá-lo."""
    calcular_metricas_busca(resultado, 0)
    if any(not grafo.possui_vertice(vertice) for vertice in resultado.ordem_visitados):
        raise ValueError("A ordem de visita contém vértice ausente no grafo.")
    if any(not grafo.possui_vertice(vertice) for vertice in resultado.caminho):
        raise ValueError("O caminho contém vértice ausente no grafo.")
    if any(
        not grafo.possui_aresta(a, b)
        for a, b in zip(resultado.caminho, resultado.caminho[1:])
    ):
        raise ValueError("O caminho contém conexão ausente no grafo.")


def _validar_configuracao(
    mapa: Mapa, grafo: Grafo, configuracao: Configuracao | None
) -> None:
    """Impede legendas N/K incompatíveis com o grafo recebido."""
    if configuracao is None:
        return
    if not isinstance(configuracao, Configuracao):
        raise TypeError("configuracao deve ser uma Configuracao.")
    if (
        configuracao.seed != mapa.seed
        or configuracao.origem != mapa.origem
        or configuracao.destino != mapa.destino
        or configuracao.n + 2 != grafo.quantidade_vertices()
    ):
        raise ValueError("A configuração não corresponde ao mapa e ao grafo.")


def _configurar_eixos(eixos: Axes, mapa: Mapa) -> None:
    """Usa os limites recebidos e preserva proporções cartesianas."""
    eixos.set_facecolor(CORES["livre"])
    eixos.set_xlim(0, mapa.largura)
    eixos.set_ylim(0, mapa.altura)
    eixos.set_aspect("equal", adjustable="box")
    eixos.set_xlabel("X (unidades cartesianas)")
    eixos.set_ylabel("Y (unidades cartesianas)")
    eixos.set_axisbelow(True)
    eixos.grid(True, color="#CBD5E1", alpha=0.45, linewidth=0.6)


def _desenhar_mapa(eixos: Axes, mapa: Mapa) -> None:
    """Desenha obstáculos reais e marcadores distintos para S e G."""
    _configurar_eixos(eixos, mapa)
    for indice, obstaculo in enumerate(mapa.obstaculos):
        eixos.add_patch(Rectangle(
            (obstaculo.x, obstaculo.y),
            obstaculo.largura,
            obstaculo.altura,
            facecolor=CORES["obstaculo"],
            edgecolor=CORES["obstaculo"],
            linewidth=0.8,
            label="Obstáculos" if indice == 0 else "_nolegend_",
            zorder=2,
        ))
    eixos.scatter(
        [mapa.origem.x], [mapa.origem.y], marker="^", s=115,
        color=CORES["origem"], edgecolors="white", linewidths=0.8,
        label="Origem S", zorder=8,
    )
    eixos.scatter(
        [mapa.destino.x], [mapa.destino.y], marker="*", s=155,
        color=CORES["destino"], edgecolors="white", linewidths=0.8,
        label="Destino G", zorder=8,
    )


def _coordenadas(grafo: Grafo, ids: tuple[str, ...]) -> list[tuple[float, float]]:
    """Consulta os pontos associados aos IDs, sem alterar sua ordem."""
    return [
        (grafo.obter_vertice(identificador).ponto.x,
         grafo.obter_vertice(identificador).ponto.y)
        for identificador in ids
    ]


def _desenhar_arestas(eixos: Axes, grafo: Grafo) -> LineCollection:
    """Cria uma linha por aresta não direcionada listada pelo próprio Grafo."""
    segmentos = [
        _coordenadas(grafo, (aresta.origem, aresta.destino))
        for aresta in grafo.listar_arestas()
    ]
    colecao = LineCollection(
        segmentos, colors=CORES["aresta"], linewidths=0.9,
        alpha=0.75, label="Arestas do PRM", zorder=3,
    )
    colecao.set_gid("arestas_prm")
    eixos.add_collection(colecao)
    return colecao


def _desenhar_vertices(
    eixos: Axes, grafo: Grafo, visitados: tuple[str, ...] = (),
    mostrar_visitados: bool = True,
) -> None:
    """Desenha amostras não visitadas e visitadas em coleções separadas."""
    ids = tuple(
        vertice.identificador for vertice in grafo.listar_vertices()
        if vertice.identificador not in ("S", "G")
    )
    conjunto_visitados = set(visitados) if mostrar_visitados else set()
    nao_visitados = tuple(i for i in ids if i not in conjunto_visitados)
    pontos = _coordenadas(grafo, nao_visitados)
    if pontos:
        colecao = eixos.scatter(
            *zip(*pontos), s=20, color=CORES["vertice"],
            label="Amostras", zorder=4,
        )
        colecao.set_gid("vertices_prm")
    if conjunto_visitados:
        pontos = _coordenadas(grafo, visitados)
        colecao = eixos.scatter(
            *zip(*pontos), s=40, color=CORES["visitado"],
            edgecolors=CORES["obstaculo"], linewidths=0.4,
            label="Visitados", zorder=6,
        )
        colecao.set_gid("vertices_visitados")


def _desenhar_identificadores(eixos: Axes, grafo: Grafo) -> None:
    """Anota IDs somente quando o consumidor pedir explicitamente."""
    for vertice in grafo.listar_vertices():
        eixos.annotate(
            vertice.identificador,
            (vertice.ponto.x, vertice.ponto.y),
            xytext=(4, 4), textcoords="offset points", fontsize=7,
            color=CORES["obstaculo"], zorder=9,
        )


def _desenhar_prm(
    eixos: Axes, grafo: Grafo, *, mostrar_arestas: bool,
    visitados: tuple[str, ...] = (), mostrar_visitados: bool = True,
    mostrar_identificadores: bool = False,
) -> None:
    """Reutiliza as mesmas convenções em PRM, busca e comparação."""
    if mostrar_arestas:
        _desenhar_arestas(eixos, grafo)
    _desenhar_vertices(eixos, grafo, visitados, mostrar_visitados)
    if mostrar_identificadores:
        _desenhar_identificadores(eixos, grafo)


def _desenhar_caminho(
    eixos: Axes, grafo: Grafo, resultado: ResultadoBusca
) -> Line2D | None:
    """Segue apenas os IDs do caminho final, nunca a ordem de exploração."""
    if not resultado.sucesso:
        return None
    pontos = _coordenadas(grafo, resultado.caminho)
    linha, = eixos.plot(
        [x for x, _ in pontos], [y for _, y in pontos],
        color=CORES[resultado.algoritmo], linewidth=2.7,
        marker="o", markersize=4, label=f"Caminho {resultado.algoritmo}",
        zorder=7,
    )
    linha.set_gid("caminho_busca")
    return linha


def _texto_metricas(
    resultado: ResultadoBusca, metricas: MetricasBusca | None
) -> str:
    """Arredonda apenas o texto, mantendo valores originais intactos."""
    distancia = (
        f"{resultado.distancia_total:.2f} u.c."
        if resultado.distancia_total is not None else "indisponível"
    )
    texto = (
        f"Visitados: {resultado.quantidade_visitados}  |  "
        f"Caminho: {resultado.quantidade_vertices_caminho} vértices, "
        f"{resultado.quantidade_arestas_caminho} arestas\n"
        f"Distância: {distancia}"
    )
    if metricas is not None:
        texto += f"  |  Tempo: {tempo_ns_para_ms(metricas.tempo_execucao_ns):.3f} ms"
    return texto


def _legenda(eixos: Axes) -> None:
    """Posiciona símbolos fora dos dados para não encobrir S, G ou caminhos."""
    eixos.legend(
        loc="upper left", bbox_to_anchor=(1.01, 1),
        fontsize=8, framealpha=0.94, borderaxespad=0,
    )


def visualizar_mapa(
    mapa: Mapa, *, tamanho_figura: tuple[float, float] = (8, 7),
    mostrar_informacoes: bool = True,
) -> Figure:
    """Retorna Figure do mapa real, sem abrir janela ou criar obstáculos."""
    if not isinstance(mapa, Mapa):
        raise TypeError("mapa deve ser uma instância de Mapa.")
    _validar_tamanho(tamanho_figura)
    figura, eixos = plt.subplots(figsize=tamanho_figura, layout="constrained")
    _desenhar_mapa(eixos, mapa)
    eixos.set_title("Mapa do ambiente" + (
        f" — seed {mapa.seed}" if mostrar_informacoes else ""
    ))
    _legenda(eixos)
    return figura


def visualizar_prm(
    mapa: Mapa, grafo: Grafo, *, configuracao: Configuracao | None = None,
    mostrar_arestas: bool = True, mostrar_identificadores: bool = False,
    mostrar_informacoes: bool = True,
    tamanho_figura: tuple[float, float] = (8, 7),
) -> Figure:
    """Mostra os vértices e cada aresta existente uma vez."""
    _validar_mapa_grafo(mapa, grafo)
    _validar_configuracao(mapa, grafo, configuracao)
    _validar_tamanho(tamanho_figura)
    figura, eixos = plt.subplots(figsize=tamanho_figura, layout="constrained")
    _desenhar_mapa(eixos, mapa)
    _desenhar_prm(
        eixos, grafo, mostrar_arestas=mostrar_arestas,
        mostrar_identificadores=mostrar_identificadores,
    )
    eixos.set_title("PRM simplificado" + (
        f" — seed {mapa.seed}" if mostrar_informacoes else ""
    ))
    if mostrar_informacoes:
        resumo = calcular_metricas_grafo(grafo)
        texto = (
            f"V = {resumo.quantidade_vertices}  |  "
            f"E = {resumo.quantidade_arestas}  |  "
            f"Grau médio = {resumo.grau_medio:.2f}"
        )
        if configuracao is not None:
            texto += f"  |  N = {configuracao.n}  |  K = {configuracao.k}"
        eixos.text(
            0.5, -0.14, texto, transform=eixos.transAxes,
            ha="center", va="top", fontsize=9,
        )
    _legenda(eixos)
    return figura


def _desenhar_resultado(
    eixos: Axes, mapa: Mapa, grafo: Grafo, resultado: ResultadoBusca,
    metricas: MetricasBusca | None, *, mostrar_arestas: bool,
    mostrar_visitados: bool, mostrar_identificadores: bool,
    mostrar_informacoes: bool,
) -> None:
    """Constrói um painel de busca com a mesma ordem visual para todos."""
    _desenhar_mapa(eixos, mapa)
    _desenhar_prm(
        eixos, grafo, mostrar_arestas=mostrar_arestas,
        visitados=resultado.ordem_visitados,
        mostrar_visitados=mostrar_visitados,
        mostrar_identificadores=mostrar_identificadores,
    )
    _desenhar_caminho(eixos, grafo, resultado)
    situacao = "caminho encontrado" if resultado.sucesso else "sem caminho"
    eixos.set_title(f"{resultado.algoritmo} — {situacao}")
    if mostrar_informacoes:
        eixos.text(
            0.5, -0.17, _texto_metricas(resultado, metricas),
            transform=eixos.transAxes, ha="center", va="top", fontsize=8,
        )
    _legenda(eixos)


def visualizar_busca(
    mapa: Mapa, grafo: Grafo, resultado: ResultadoBusca,
    metricas: MetricasBusca | None = None, *,
    mostrar_arestas: bool = True, mostrar_visitados: bool = True,
    mostrar_identificadores: bool = False,
    mostrar_informacoes: bool = True,
    tamanho_figura: tuple[float, float] = (8, 7),
) -> Figure:
    """Retorna uma figura da busca já realizada, com métricas opcionais."""
    _validar_mapa_grafo(mapa, grafo)
    _validar_resultado(grafo, resultado)
    if metricas is not None and (
        not isinstance(metricas, MetricasBusca) or metricas.resultado is not resultado
    ):
        raise ValueError("As métricas devem pertencer ao resultado recebido.")
    _validar_tamanho(tamanho_figura)
    figura, eixos = plt.subplots(figsize=tamanho_figura, layout="constrained")
    _desenhar_resultado(
        eixos, mapa, grafo, resultado, metricas,
        mostrar_arestas=mostrar_arestas,
        mostrar_visitados=mostrar_visitados,
        mostrar_identificadores=mostrar_identificadores,
        mostrar_informacoes=mostrar_informacoes,
    )
    return figura


def visualizar_comparacao(
    mapa: Mapa, grafo: Grafo,
    resultados: Mapping[str, ResultadoBusca | MetricasBusca], *,
    configuracao: Configuracao | None = None,
    mostrar_arestas: bool = True, mostrar_visitados: bool = True,
    mostrar_identificadores: bool = False,
    mostrar_informacoes: bool = True,
    tamanho_figura: tuple[float, float] = (22, 8),
) -> Figure:
    """Compara três resultados prévios no mesmo mapa e grafo, sem buscá-los."""
    _validar_mapa_grafo(mapa, grafo)
    _validar_configuracao(mapa, grafo, configuracao)
    _validar_tamanho(tamanho_figura)
    if not isinstance(resultados, Mapping):
        raise TypeError("resultados deve mapear bfs, dfs e dijkstra.")
    pares = []
    for chave, algoritmo in (
        ("bfs", "BFS"), ("dfs", "DFS"), ("dijkstra", "Dijkstra")
    ):
        if chave not in resultados:
            raise ValueError(f"Falta o resultado de {chave}.")
        valor = resultados[chave]
        metrica = valor if isinstance(valor, MetricasBusca) else None
        resultado = metrica.resultado if metrica is not None else valor
        _validar_resultado(grafo, resultado)
        if resultado.algoritmo != algoritmo:
            raise ValueError(f"O resultado de {chave} possui algoritmo distinto.")
        pares.append((resultado, metrica))
    figura, eixos = plt.subplots(
        1, 3, figsize=tamanho_figura, layout="constrained"
    )
    for eixos_painel, (resultado, metrica) in zip(eixos, pares):
        _desenhar_resultado(
            eixos_painel, mapa, grafo, resultado, metrica,
            mostrar_arestas=mostrar_arestas,
            mostrar_visitados=mostrar_visitados,
            mostrar_identificadores=mostrar_identificadores,
            mostrar_informacoes=mostrar_informacoes,
        )
    titulo = f"Comparação das buscas — seed {mapa.seed}"
    if configuracao is not None:
        titulo += f" — N = {configuracao.n}, K = {configuracao.k}"
    figura.suptitle(titulo, fontsize=14)
    return figura


def atualizar_quadro_exploracao(
    quadro: int, grafo: Grafo, resultado: ResultadoBusca,
    visitados: PathCollection, atual: PathCollection,
    caminho: Line2D, contador: Text,
) -> tuple[PathCollection, PathCollection, Line2D, Text]:
    """Atualiza artistas existentes; quadro 0 é inicial e o último é final.

    O avanço representa a ordem de processamento, não as fronteiras internas.
    Esta função pública facilita testes da progressão sem métodos privados do
    Matplotlib. Não liga vértices visitados entre si.
    """
    total = len(resultado.ordem_visitados)
    if type(quadro) is not int or not 0 <= quadro <= total + 1:
        raise ValueError("quadro deve estar entre 0 e visitados + 1.")
    quantidade = min(quadro, total)
    pontos = _coordenadas(grafo, resultado.ordem_visitados[:quantidade])
    visitados.set_offsets(pontos if pontos else np.empty((0, 2)))
    if quantidade:
        ponto_atual = pontos[-1]
        atual.set_offsets([ponto_atual])
        atual.set_visible(quadro <= total)
        identificador = resultado.ordem_visitados[quantidade - 1]
    else:
        atual.set_offsets(np.empty((0, 2)))
        atual.set_visible(False)
        identificador = "—"
    if quadro == total + 1:
        if resultado.sucesso:
            coordenadas = _coordenadas(grafo, resultado.caminho)
            caminho.set_data(
                [x for x, _ in coordenadas], [y for _, y in coordenadas]
            )
            caminho.set_visible(True)
            estado = "caminho encontrado"
        else:
            caminho.set_data([], [])
            caminho.set_visible(False)
            estado = "nenhum caminho encontrado"
    else:
        caminho.set_data([], [])
        caminho.set_visible(False)
        estado = f"atual: {identificador}"
    contador.set_text(f"Explorados: {quantidade}/{total} — {estado}")
    return visitados, atual, caminho, contador


def animar_busca(
    mapa: Mapa, grafo: Grafo, resultado: ResultadoBusca,
    intervalo_ms: int = 100, *, mostrar_arestas: bool = True,
    mostrar_identificadores: bool = False,
    tamanho_figura: tuple[float, float] = (8, 7),
) -> FuncAnimation:
    """Reproduz a ordem registrada e retorna FuncAnimation com figura acessível.

    A figura fica em ``animacao.figura``; o chamador deve manter a referência
    da animação enquanto desejar reproduzi-la.
    Nenhuma busca é refeita e o tempo da animação não integra a métrica.
    """
    _validar_mapa_grafo(mapa, grafo)
    _validar_resultado(grafo, resultado)
    _validar_tamanho(tamanho_figura)
    if type(intervalo_ms) is not int or intervalo_ms <= 0:
        raise ValueError("intervalo_ms deve ser um inteiro positivo.")
    figura, eixos = plt.subplots(figsize=tamanho_figura, layout="constrained")
    _desenhar_mapa(eixos, mapa)
    _desenhar_prm(
        eixos, grafo, mostrar_arestas=mostrar_arestas,
        mostrar_identificadores=mostrar_identificadores,
    )
    eixos.set_title(f"Exploração progressiva — {resultado.algoritmo}")
    visitados = eixos.scatter(
        [], [], s=42, color=CORES["visitado"],
        edgecolors=CORES["obstaculo"], linewidths=0.4,
        label="Visitados", zorder=6,
    )
    visitados.set_gid("animacao_visitados")
    atual = eixos.scatter(
        [], [], s=85, facecolors="none", edgecolors=CORES["obstaculo"],
        linewidths=1.4, label="Atual", zorder=7,
    )
    atual.set_gid("animacao_atual")
    caminho, = eixos.plot(
        [], [], color=CORES[resultado.algoritmo], linewidth=2.7,
        marker="o", markersize=4,
        label=f"Caminho {resultado.algoritmo}", zorder=7,
    )
    caminho.set_gid("animacao_caminho")
    contador = eixos.text(
        0.5, -0.17, "", transform=eixos.transAxes,
        ha="center", va="top", fontsize=9,
    )
    contador.set_gid("animacao_contador")
    _legenda(eixos)
    atual.set_visible(False)
    caminho.set_visible(False)

    def atualizar(quadro: int):
        return atualizar_quadro_exploracao(
            quadro, grafo, resultado, visitados, atual, caminho, contador
        )

    atualizar(0)
    animacao = FuncAnimation(
        figura, atualizar, frames=range(len(resultado.ordem_visitados) + 2),
        interval=intervalo_ms, repeat=False, blit=False,
    )
    animacao.figura = figura
    return animacao
