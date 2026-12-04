"""BFS, DFS e Dijkstra sobre a lista de adjacência própria do projeto.

Um vértice é visitado quando sai da fronteira e é processado pela primeira
vez. Cada chamada mantém seus estados locais e preserva o grafo recebido.
"""

from dataclasses import dataclass
from math import inf, isfinite
from typing import Mapping

from .fronteiras import FronteiraFIFO, FronteiraLIFO, FronteiraPrioridade
from .grafo import Grafo


@dataclass(frozen=True, slots=True)
class ResultadoBusca:
    """Resultado imutável comum às três buscas, sem métricas de tempo."""

    algoritmo: str
    origem: str
    destino: str
    sucesso: bool
    ordem_visitados: tuple[str, ...]
    quantidade_visitados: int
    caminho: tuple[str, ...]
    quantidade_vertices_caminho: int
    quantidade_arestas_caminho: int
    distancia_total: float | None


def _validar_extremos(grafo: Grafo, origem: str, destino: str) -> None:
    """Exige que ambos os IDs pertençam ao mesmo grafo."""
    if not grafo.possui_vertice(origem):
        raise KeyError(f"A origem {origem!r} não existe no grafo.")
    if not grafo.possui_vertice(destino):
        raise KeyError(f"O destino {destino!r} não existe no grafo.")


def _reconstruir_caminho(
    predecessores: Mapping[str, str | None], origem: str, destino: str
) -> tuple[str, ...]:
    """Segue predecessores até a origem e rejeita lacunas ou ciclos."""
    caminho_inverso: list[str] = []
    encontrados: set[str] = set()
    atual = destino
    while True:
        if atual in encontrados:
            raise ValueError("Existe ciclo na cadeia de predecessores.")
        encontrados.add(atual)
        caminho_inverso.append(atual)
        if atual == origem:
            break
        anterior = predecessores.get(atual)
        if anterior is None:
            raise ValueError("A cadeia de predecessores não alcança a origem.")
        atual = anterior
    caminho_inverso.reverse()
    return tuple(caminho_inverso)


def _distancia_do_caminho(grafo: Grafo, caminho: tuple[str, ...]) -> float:
    """Soma pesos armazenados e verifica cada conexão reconstruída."""
    distancia = 0.0
    for origem, destino in zip(caminho, caminho[1:]):
        if not grafo.possui_aresta(origem, destino):
            raise ValueError("O caminho reconstruído contém uma aresta ausente.")
        distancia += grafo.obter_peso(origem, destino)
        if not isfinite(distancia):
            raise ValueError("A distância total do caminho não é finita.")
    return distancia


def _montar_resultado(
    grafo: Grafo,
    algoritmo: str,
    origem: str,
    destino: str,
    visitados: list[str],
    predecessores: Mapping[str, str | None],
    sucesso: bool,
) -> ResultadoBusca:
    """Aplica a convenção única de contagens e ausência de solução."""
    ordem = tuple(visitados)
    if not sucesso:
        return ResultadoBusca(
            algoritmo, origem, destino, False, ordem, len(ordem), (), 0, 0,
            None,
        )
    caminho = _reconstruir_caminho(predecessores, origem, destino)
    distancia = _distancia_do_caminho(grafo, caminho)
    return ResultadoBusca(
        algoritmo, origem, destino, True, ordem, len(ordem), caminho,
        len(caminho), len(caminho) - 1, distancia,
    )


def busca_em_largura(grafo: Grafo, origem: str, destino: str) -> ResultadoBusca:
    """BFS com FIFO; minimiza o número de arestas do caminho encontrado.

    IDs ausentes lançam KeyError. Os vizinhos são enfileirados na ordem de
    ``Grafo.obter_vizinhos`` e marcados como descobertos ao entrar na fila.
    """
    _validar_extremos(grafo, origem, destino)
    fronteira: FronteiraFIFO[str] = FronteiraFIFO()
    fronteira.adicionar(origem)
    descobertos = {origem}
    predecessores: dict[str, str | None] = {origem: None}
    visitados: list[str] = []
    while not fronteira.esta_vazia():
        atual = fronteira.remover()
        visitados.append(atual)
        if atual == destino:
            return _montar_resultado(
                grafo, "BFS", origem, destino, visitados,
                predecessores, True,
            )
        for vizinho in grafo.obter_vizinhos(atual):
            if vizinho not in descobertos:
                descobertos.add(vizinho)
                predecessores[vizinho] = atual
                fronteira.adicionar(vizinho)
    return _montar_resultado(
        grafo, "BFS", origem, destino, visitados, predecessores, False,
    )


def busca_em_profundidade(
    grafo: Grafo, origem: str, destino: str
) -> ResultadoBusca:
    """DFS iterativa com LIFO; visita primeiro o primeiro vizinho listado.

    Vizinhos são empilhados na ordem inversa da consulta para que o primeiro
    seja removido antes. O predecessor é fixado ao processar o vértice pela
    primeira vez; entradas repetidas na pilha são ignoradas nesse momento.
    """
    _validar_extremos(grafo, origem, destino)
    fronteira: FronteiraLIFO[tuple[str, str | None]] = FronteiraLIFO()
    fronteira.adicionar((origem, None))
    processados: set[str] = set()
    predecessores: dict[str, str | None] = {}
    visitados: list[str] = []
    while not fronteira.esta_vazia():
        atual, anterior = fronteira.remover()
        if atual in processados:
            continue
        processados.add(atual)
        predecessores[atual] = anterior
        visitados.append(atual)
        if atual == destino:
            return _montar_resultado(
                grafo, "DFS", origem, destino, visitados,
                predecessores, True,
            )
        for vizinho in reversed(tuple(grafo.obter_vizinhos(atual))):
            if vizinho not in processados:
                fronteira.adicionar((vizinho, atual))
    return _montar_resultado(
        grafo, "DFS", origem, destino, visitados, predecessores, False,
    )


def dijkstra(grafo: Grafo, origem: str, destino: str) -> ResultadoBusca:
    """Encontra o menor custo acumulado com relaxamento e heap mínimo.

    Empates no heap seguem a ordem de inserção. Um predecessor só muda com
    custo estritamente menor; entradas obsoletas ou já finalizadas são
    descartadas antes de contar o vértice como visitado.
    """
    _validar_extremos(grafo, origem, destino)
    fronteira = FronteiraPrioridade()
    fronteira.adicionar(origem, 0.0)
    melhores: dict[str, float] = {origem: 0.0}
    predecessores: dict[str, str | None] = {origem: None}
    processados: set[str] = set()
    visitados: list[str] = []
    while not fronteira.esta_vazia():
        custo, atual = fronteira.remover()
        if atual in processados or custo != melhores[atual]:
            continue
        processados.add(atual)
        visitados.append(atual)
        if atual == destino:
            return _montar_resultado(
                grafo, "Dijkstra", origem, destino, visitados,
                predecessores, True,
            )
        for vizinho, peso in grafo.obter_vizinhos(atual).items():
            if vizinho in processados:
                continue
            novo_custo = custo + peso
            if not isfinite(novo_custo):
                raise ValueError("O custo acumulado não é finito.")
            if novo_custo < melhores.get(vizinho, inf):
                melhores[vizinho] = novo_custo
                predecessores[vizinho] = atual
                fronteira.adicionar(vizinho, novo_custo)
    return _montar_resultado(
        grafo, "Dijkstra", origem, destino, visitados, predecessores, False,
    )
