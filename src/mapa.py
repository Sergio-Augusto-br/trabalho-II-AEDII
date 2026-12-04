"""Geração e validação de mapas sem depender do PRM.

A grade auxiliar aproxima a conectividade do espaço contínuo: um resultado
positivo fornece uma sequência de segmentos livres; um resultado negativo
não prova matematicamente que inexista outro caminho contínuo.
"""

from bisect import bisect_left
from collections import deque
from dataclasses import dataclass
from math import floor
from numbers import Real
from random import Random

from .configuracao import Configuracao
from .geometria import (
    Ponto,
    Retangulo,
    ponto_dentro_dos_limites,
    ponto_em_retangulo,
    ponto_livre,
    segmento_livre,
    validar_numero_finito,
)


@dataclass(frozen=True, slots=True)
class Mapa:
    """Ambiente, posições S/G e obstáculos, sem vértices ou arestas do PRM."""

    largura: Real
    altura: Real
    seed: int
    origem: Ponto
    destino: Ponto
    obstaculos: tuple[Retangulo, ...]

    def __post_init__(self) -> None:
        """Conserva uma cópia imutável da coleção de obstáculos."""
        try:
            obstaculos = tuple(self.obstaculos)
        except TypeError as erro:
            raise TypeError(
                "obstaculos deve ser uma coleção de retângulos."
            ) from erro
        object.__setattr__(self, "obstaculos", obstaculos)


def _validar_limite(valor: int, nome: str) -> None:
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise TypeError(f"{nome} deve ser um inteiro positivo.")
    if valor <= 0:
        raise ValueError(f"{nome} deve ser positivo.")


def gerar_obstaculos(
    configuracao: Configuracao,
    gerador: Random | None = None,
    limite_tentativas_por_obstaculo: int = 1000,
) -> tuple[Retangulo, ...]:
    """Gera obstáculos dentro do ambiente, sem ocupar S ou G.

    Args:
        configuracao: Parâmetros validados da Etapa 02.
        gerador: Random local compartilhável entre candidatos; se omitido,
            usa uma nova instância com a seed da configuração.
        limite_tentativas_por_obstaculo: Máximo de sorteios por obstáculo.

    Returns:
        Tupla com exatamente a quantidade configurada de retângulos.

    Raises:
        TypeError, ValueError: Limite de tentativas inválido.
        RuntimeError: Não foi possível posicionar algum obstáculo.
    """
    _validar_limite(
        limite_tentativas_por_obstaculo,
        "limite_tentativas_por_obstaculo",
    )
    if gerador is None:
        gerador = Random(configuracao.seed)

    obstaculos: list[Retangulo] = []
    for indice in range(configuracao.quantidade_obstaculos):
        for _ in range(limite_tentativas_por_obstaculo):
            largura = gerador.uniform(
                configuracao.dimensao_minima_obstaculos,
                configuracao.dimensao_maxima_obstaculos,
            )
            altura = gerador.uniform(
                configuracao.dimensao_minima_obstaculos,
                configuracao.dimensao_maxima_obstaculos,
            )
            x = gerador.uniform(0, configuracao.largura - largura)
            y = gerador.uniform(0, configuracao.altura - altura)
            obstaculo = Retangulo(x, y, largura, altura)
            if (
                obstaculo.x + obstaculo.largura > configuracao.largura
                or obstaculo.y + obstaculo.altura > configuracao.altura
                or ponto_em_retangulo(configuracao.origem, obstaculo)
                or ponto_em_retangulo(configuracao.destino, obstaculo)
            ):
                continue
            obstaculos.append(obstaculo)
            break
        else:
            raise RuntimeError(
                f"Não foi possível posicionar o obstáculo {indice + 1} "
                f"em {limite_tentativas_por_obstaculo} tentativas."
            )
    return tuple(obstaculos)


def validar_mapa(
    mapa: Mapa, configuracao: Configuracao | None = None
) -> None:
    """Valida a estrutura do mapa, sem verificar conectividade física.

    Args:
        mapa: Ambiente e coleção de obstáculos a conferir.
        configuracao: Se fornecida, compara parâmetros, quantidade e
            dimensões configuradas dos obstáculos.

    Returns:
        None quando a estrutura é válida.

    Raises:
        TypeError: Tipos incompatíveis.
        ValueError: Dimensões, posições ou obstáculos inválidos.
    """
    for nome in ("largura", "altura"):
        validar_numero_finito(getattr(mapa, nome), nome)
    if mapa.largura != 100 or mapa.altura != 100:
        raise ValueError("O mapa acadêmico deve medir 100 × 100.")
    if isinstance(mapa.seed, bool) or not isinstance(mapa.seed, int):
        raise TypeError("A seed do mapa deve ser inteira.")
    if not isinstance(mapa.origem, Ponto):
        raise TypeError("A origem do mapa deve ser um Ponto.")
    if not isinstance(mapa.destino, Ponto):
        raise TypeError("O destino do mapa deve ser um Ponto.")
    if not ponto_dentro_dos_limites(mapa.origem, mapa.largura, mapa.altura):
        raise ValueError("A origem está fora dos limites do mapa.")
    if not ponto_dentro_dos_limites(mapa.destino, mapa.largura, mapa.altura):
        raise ValueError("O destino está fora dos limites do mapa.")
    if mapa.origem == mapa.destino:
        raise ValueError("A origem e o destino devem ser distintos.")

    for indice, obstaculo in enumerate(mapa.obstaculos, 1):
        if not isinstance(obstaculo, Retangulo):
            raise TypeError(f"O obstáculo {indice} deve ser um Retangulo.")
        if (
            obstaculo.x < 0
            or obstaculo.y < 0
            or obstaculo.x + obstaculo.largura > mapa.largura
            or obstaculo.y + obstaculo.altura > mapa.altura
        ):
            raise ValueError(f"O obstáculo {indice} está fora do mapa.")

    if not ponto_livre(
        mapa.origem, mapa.obstaculos, mapa.largura, mapa.altura
    ):
        raise ValueError("A origem está ocupada por um obstáculo.")
    if not ponto_livre(
        mapa.destino, mapa.obstaculos, mapa.largura, mapa.altura
    ):
        raise ValueError("O destino está ocupado por um obstáculo.")

    if configuracao is not None:
        if (
            mapa.largura != configuracao.largura
            or mapa.altura != configuracao.altura
            or mapa.seed != configuracao.seed
            or mapa.origem != configuracao.origem
            or mapa.destino != configuracao.destino
        ):
            raise ValueError("O mapa diverge da configuração informada.")
        if len(mapa.obstaculos) != configuracao.quantidade_obstaculos:
            raise ValueError(
                "A quantidade de obstáculos diverge da configuração."
            )
        for obstaculo in mapa.obstaculos:
            if not (
                configuracao.dimensao_minima_obstaculos
                <= obstaculo.largura
                <= configuracao.dimensao_maxima_obstaculos
                and configuracao.dimensao_minima_obstaculos
                <= obstaculo.altura
                <= configuracao.dimensao_maxima_obstaculos
            ):
                raise ValueError(
                    "As dimensões de um obstáculo divergem da configuração."
                )


def _validar_resolucao(resolucao: Real) -> None:
    validar_numero_finito(resolucao, "resolução da grade")
    if resolucao <= 0:
        raise ValueError("A resolução da grade deve ser positiva.")


def _coordenadas_grade(limite: Real, resolucao: Real) -> list[Real]:
    """Inclui zero e o limite, mesmo quando não são múltiplos da resolução."""
    passos = floor(limite / resolucao)
    coordenadas = [min(indice * resolucao, limite)
                   for indice in range(passos + 1)]
    if coordenadas[-1] < limite:
        coordenadas.append(limite)
    return coordenadas


def _indices_proximos(coordenada: Real, eixo: list[Real]) -> set[int]:
    """Obtém os índices que delimitam a célula que contém a coordenada."""
    superior = bisect_left(eixo, coordenada)
    return {
        max(0, superior - 1),
        min(superior, len(eixo) - 1),
    }


def existe_caminho_fisico(mapa: Mapa, resolucao: Real = 1) -> bool:
    """Busca conectividade em grade de quatro vizinhos independente do PRM.

    Args:
        mapa: Mapa estruturalmente válido.
        resolucao: Distância positiva entre linhas da grade, em unidades
            cartesianas. O padrão é 1.

    Returns:
        True se houver conexão direta ou uma cadeia de segmentos livres.
        False pode ser falso negativo da discretização.

    Raises:
        TypeError, ValueError: Mapa ou resolução inválidos, ou grade
            acima do limite de 1.000.000 de posições.

    Os nós são cruzamentos (x_i, y_j), incluindo bordas do ambiente.
    S/G ligam-se aos cantos livres da célula que os contém por segmentos
    geometricamente válidos. Cada aresta da grade também passa em
    segmento_livre.
    """
    _validar_resolucao(resolucao)
    validar_mapa(mapa)
    if segmento_livre(
        mapa.origem, mapa.destino, mapa.obstaculos,
        mapa.largura, mapa.altura,
    ):
        return True

    # O limite impede alocação excessiva para resoluções impraticáveis.
    quantidade_x = floor(mapa.largura / resolucao) + 2
    quantidade_y = floor(mapa.altura / resolucao) + 2
    if quantidade_x * quantidade_y > 1_000_000:
        raise ValueError(
            "A resolução produz mais de 1.000.000 pontos de grade."
        )
    xs = _coordenadas_grade(mapa.largura, resolucao)
    ys = _coordenadas_grade(mapa.altura, resolucao)
    pontos: dict[tuple[int, int], Ponto] = {}
    livres: dict[tuple[int, int], bool] = {}

    def ponto_grade(indice: tuple[int, int]) -> Ponto:
        if indice not in pontos:
            pontos[indice] = Ponto(xs[indice[0]], ys[indice[1]])
        return pontos[indice]

    def esta_livre(indice: tuple[int, int]) -> bool:
        if indice not in livres:
            livres[indice] = ponto_livre(
                ponto_grade(indice), mapa.obstaculos,
                mapa.largura, mapa.altura,
            )
        return livres[indice]

    def conexoes(ponto: Ponto) -> set[tuple[int, int]]:
        candidatos = (
            (i, j)
            for i in _indices_proximos(ponto.x, xs)
            for j in _indices_proximos(ponto.y, ys)
        )
        return {
            indice for indice in candidatos
            if esta_livre(indice)
            and segmento_livre(
                ponto, ponto_grade(indice), mapa.obstaculos,
                mapa.largura, mapa.altura,
            )
        }

    iniciais = conexoes(mapa.origem)
    objetivos = conexoes(mapa.destino)
    if not iniciais or not objetivos:
        return False

    fila = deque(sorted(iniciais))
    visitados = set(iniciais)
    while fila:
        atual = fila.popleft()
        if atual in objetivos:
            return True
        i, j = atual
        for vizinho in ((i + 1, j), (i, j + 1), (i - 1, j), (i, j - 1)):
            if (
                vizinho in visitados
                or not 0 <= vizinho[0] < len(xs)
                or not 0 <= vizinho[1] < len(ys)
                or not esta_livre(vizinho)
                or not segmento_livre(
                    ponto_grade(atual), ponto_grade(vizinho),
                    mapa.obstaculos, mapa.largura, mapa.altura,
                )
            ):
                continue
            visitados.add(vizinho)
            fila.append(vizinho)
    return False


def gerar_mapa(
    configuracao: Configuracao,
    resolucao: Real = 1,
    limite_tentativas_mapa: int = 100,
    limite_tentativas_por_obstaculo: int = 1000,
) -> Mapa:
    """Gera candidatos até obter um mapa estrutural e fisicamente válido.

    Args:
        configuracao: Parâmetros originais, preservados.
        resolucao: Resolução da grade auxiliar; padrão 1.
        limite_tentativas_mapa: Máximo de candidatos completos; padrão 100.
        limite_tentativas_por_obstaculo: Máximo de sorteios para cada
            obstáculo; padrão 1.000.

    Returns:
        Primeiro Mapa aprovado na sequência da seed.

    Raises:
        TypeError, ValueError: Resolução ou limites inválidos.
        RuntimeError: Nenhum candidato aprovado no limite informado.

    Mantém um único Random local durante todas as tentativas.
    """
    _validar_resolucao(resolucao)
    _validar_limite(limite_tentativas_mapa, "limite_tentativas_mapa")
    _validar_limite(
        limite_tentativas_por_obstaculo,
        "limite_tentativas_por_obstaculo",
    )
    gerador = Random(configuracao.seed)
    ultima_falha = "nenhum candidato foi aceito pela grade"
    for _ in range(limite_tentativas_mapa):
        try:
            obstaculos = gerar_obstaculos(
                configuracao, gerador, limite_tentativas_por_obstaculo
            )
        except RuntimeError as erro:
            ultima_falha = str(erro)
            continue
        candidato = Mapa(
            configuracao.largura,
            configuracao.altura,
            configuracao.seed,
            configuracao.origem,
            configuracao.destino,
            obstaculos,
        )
        try:
            validar_mapa(candidato, configuracao)
        except ValueError as erro:
            ultima_falha = str(erro)
            continue
        if existe_caminho_fisico(candidato, resolucao):
            return candidato
        ultima_falha = "mapa candidato sem conexão na grade auxiliar"
    raise RuntimeError(
        f"Não foi possível gerar mapa válido após "
        f"{limite_tentativas_mapa} tentativas. Última falha: {ultima_falha}."
    )
