"""Métricas estruturais e cronômetros isolados para PRM e buscas.

Os tempos usam nanossegundos de ``perf_counter_ns``. O relógio mede a chamada
inteira de ``construir_prm`` (inclusive sua auditoria final) ou da busca
(inclusive reconstrução e cálculo da distância). Consolidação de métricas,
impressão, visualização e exportação ficam fora dos intervalos medidos.
"""

import time
from dataclasses import dataclass
from math import isfinite

from .buscas import (
    ResultadoBusca,
    busca_em_largura,
    busca_em_profundidade,
    dijkstra,
)
from .configuracao import Configuracao
from .grafo import Grafo
from .mapa import Mapa
from .prm import construir_prm


@dataclass(frozen=True, slots=True)
class MetricasGrafo:
    """V, E não direcionadas e grau médio adimensional."""

    quantidade_vertices: int
    quantidade_arestas: int
    grau_medio: float


@dataclass(frozen=True, slots=True)
class MetricasBusca:
    """Resultado original e duração; contagens são consultadas sem duplicação.

    ``resultado`` mantém caminho e ordem de visita para consumidores futuros.
    A imutabilidade do registro não altera o grafo de origem.
    """

    resultado: ResultadoBusca
    tempo_execucao_ns: int

    @property
    def algoritmo(self) -> str:
        return self.resultado.algoritmo

    @property
    def sucesso(self) -> bool:
        return self.resultado.sucesso

    @property
    def quantidade_visitados(self) -> int:
        return self.resultado.quantidade_visitados

    @property
    def quantidade_vertices_caminho(self) -> int:
        return self.resultado.quantidade_vertices_caminho

    @property
    def quantidade_arestas_caminho(self) -> int:
        return self.resultado.quantidade_arestas_caminho

    @property
    def distancia_total(self) -> float | None:
        return self.resultado.distancia_total


@dataclass(frozen=True, slots=True)
class MedicaoPRM:
    """Grafo construído, duração da construção e suas métricas estruturais.

    O registro é imutável, mas o objeto ``grafo`` mantém sua API mutável.
    """

    grafo: Grafo
    tempo_construcao_ns: int
    metricas_grafo: MetricasGrafo


def _validar_tempo_ns(tempo_ns: int) -> None:
    """Aceita somente nanossegundos inteiros não negativos."""
    if type(tempo_ns) is not int:
        raise TypeError("O tempo deve ser um inteiro de nanossegundos.")
    if tempo_ns < 0:
        raise ValueError("O tempo medido não pode ser negativo.")


def tempo_ns_para_ms(tempo_ns: int) -> float:
    """Converte nanossegundos em milissegundos para futura apresentação."""
    _validar_tempo_ns(tempo_ns)
    return tempo_ns / 1_000_000


def calcular_metricas_grafo(grafo: Grafo) -> MetricasGrafo:
    """Consulta V, E e 2E/V em O(1), sem percorrer o grafo."""
    if not isinstance(grafo, Grafo):
        raise TypeError("grafo deve ser uma instância de Grafo.")
    return MetricasGrafo(
        grafo.quantidade_vertices(),
        grafo.quantidade_arestas(),
        grafo.grau_medio(),
    )


def calcular_metricas_busca(
    resultado: ResultadoBusca, tempo_execucao_ns: int
) -> MetricasBusca:
    """Confere invariantes básicos e associa o tempo ao resultado existente.

    A validação é O(V + L) pela ordem de visita e pelo caminho; não confere
    arestas porque a busca já fez isso e o grafo não integra este contrato.
    """
    if not isinstance(resultado, ResultadoBusca):
        raise TypeError("resultado deve ser uma instância de ResultadoBusca.")
    _validar_tempo_ns(tempo_execucao_ns)
    if resultado.algoritmo not in ("BFS", "DFS", "Dijkstra"):
        raise ValueError("O algoritmo do resultado é desconhecido.")
    if type(resultado.sucesso) is not bool:
        raise ValueError("O indicador de sucesso deve ser booleano.")
    ordem = resultado.ordem_visitados
    if (
        not isinstance(ordem, tuple)
        or not ordem
        or ordem[0] != resultado.origem
        or len(ordem) != resultado.quantidade_visitados
        or len(set(ordem)) != len(ordem)
    ):
        raise ValueError("A contagem ou ordem de vértices visitados é inconsistente.")
    caminho = resultado.caminho
    if resultado.sucesso:
        if (
            not isinstance(caminho, tuple)
            or not caminho
            or caminho[0] != resultado.origem
            or caminho[-1] != resultado.destino
            or ordem[-1] != resultado.destino
            or resultado.quantidade_vertices_caminho != len(caminho)
            or resultado.quantidade_arestas_caminho != len(caminho) - 1
            or resultado.distancia_total is None
            or not isfinite(resultado.distancia_total)
            or resultado.distancia_total < 0
            or (len(caminho) > 1 and resultado.distancia_total == 0)
        ):
            raise ValueError("O resultado de busca com sucesso é inconsistente.")
        if len(caminho) == 1 and resultado.distancia_total != 0:
            raise ValueError("Um caminho unitário deve ter distância zero.")
    elif (
        caminho != ()
        or resultado.destino in ordem
        or resultado.origem == resultado.destino
        or resultado.quantidade_vertices_caminho != 0
        or resultado.quantidade_arestas_caminho != 0
        or resultado.distancia_total is not None
    ):
        raise ValueError(
            "Uma busca sem solução deve ter caminho vazio e distância None."
        )
    return MetricasBusca(resultado, tempo_execucao_ns)


def _duracao_ns(inicio: int, fim: int) -> int:
    """Rejeita leituras regressivas do relógio."""
    duracao = fim - inicio
    _validar_tempo_ns(duracao)
    return duracao


def medir_construcao_prm(mapa: Mapa, configuracao: Configuracao) -> MedicaoPRM:
    """Mede somente ``construir_prm`` e retorna o mesmo grafo construído.

    O intervalo inclui a validação final executada por ``construir_prm``.
    Geração do mapa, consolidação e apresentação ficam fora dele.
    """
    inicio = time.perf_counter_ns()
    grafo = construir_prm(mapa, configuracao)
    fim = time.perf_counter_ns()
    duracao = _duracao_ns(inicio, fim)
    return MedicaoPRM(grafo, duracao, calcular_metricas_grafo(grafo))


_BUSCAS = {
    "bfs": busca_em_largura,
    "dfs": busca_em_profundidade,
    "dijkstra": dijkstra,
}


def medir_busca(
    grafo: Grafo, origem: str, destino: str, algoritmo: str
) -> MetricasBusca:
    """Mede uma busca única; retorna também seu ``ResultadoBusca`` original.

    Aceita ``bfs``, ``dfs`` e ``dijkstra`` em minúsculas. O intervalo inclui
    exploração, reconstrução e soma da distância, mas não consolidação.
    """
    if not isinstance(algoritmo, str) or algoritmo not in _BUSCAS:
        raise ValueError("algoritmo deve ser 'bfs', 'dfs' ou 'dijkstra'.")
    busca = _BUSCAS[algoritmo]
    inicio = time.perf_counter_ns()
    resultado = busca(grafo, origem, destino)
    fim = time.perf_counter_ns()
    return calcular_metricas_busca(resultado, _duracao_ns(inicio, fim))


def medir_todas_buscas(
    grafo: Grafo, origem: str = "S", destino: str = "G"
) -> dict[str, MetricasBusca]:
    """Executa as três buscas, nesta ordem, sobre a mesma instância de Grafo.

    Cada chamada possui estado próprio e cronômetro separado. Uma medição
    isolada não permite concluir qual algoritmo é mais rápido em geral.
    """
    return {
        algoritmo: medir_busca(grafo, origem, destino, algoritmo)
        for algoritmo in _BUSCAS
    }
