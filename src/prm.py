"""Amostragem e construção determinística de um PRM simplificado.

Este módulo usa o grafo próprio do projeto e a geometria analítica existente.
A construção aceita componentes desconexas; encontrar um caminho cabe às
buscas de uma etapa posterior.
"""

from math import isfinite
from random import Random

from .configuracao import Configuracao
from .geometria import Ponto, distancia_euclidiana, ponto_livre, segmento_livre
from .grafo import Grafo
from .mapa import Mapa, validar_mapa


def _validar_inteiro_positivo(valor: int, nome: str) -> None:
    """Rejeita booleanos, valores não inteiros e valores não positivos."""
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise TypeError(f"{nome} deve ser um inteiro positivo.")
    if valor <= 0:
        raise ValueError(f"{nome} deve ser positivo.")


def gerar_amostras(
    mapa: Mapa,
    n: int,
    gerador: Random,
    limite_tentativas: int | None = None,
) -> tuple[Ponto, ...]:
    """Obtém exatamente N pontos livres e distintos de S/G.

    Usa o gerador fornecido e, por padrão, até ``1000 * n`` pares de sorteios.
    Lança RuntimeError se o orçamento acabar sem completar as amostras.
    """
    validar_mapa(mapa)
    _validar_inteiro_positivo(n, "N")
    if limite_tentativas is None:
        limite_tentativas = 1000 * n
    _validar_inteiro_positivo(limite_tentativas, "limite_tentativas")

    ocupados = {mapa.origem, mapa.destino}
    amostras: list[Ponto] = []
    for _ in range(limite_tentativas):
        ponto = Ponto(
            gerador.uniform(0, mapa.largura),
            gerador.uniform(0, mapa.altura),
        )
        if ponto in ocupados or not ponto_livre(
            ponto, mapa.obstaculos, mapa.largura, mapa.altura
        ):
            continue
        amostras.append(ponto)
        ocupados.add(ponto)
        if len(amostras) == n:
            return tuple(amostras)
    raise RuntimeError(
        f"Amostragem do PRM incompleta: {len(amostras)} de {n} pontos livres "
        f"após {limite_tentativas} tentativas."
    )


def identificar_vizinhos_mais_proximos(
    grafo: Grafo, identificador: str, k: int
) -> tuple[str, ...]:
    """Seleciona K outros vértices por distância e ordem de inserção.

    Calcula todas as distâncias e ordena antes de qualquer teste de colisão.
    Empates são desfeitos pela posição do candidato em ``listar_vertices``.
    """
    _validar_inteiro_positivo(k, "K")
    vertices = grafo.listar_vertices()
    if k > len(vertices) - 1:
        raise ValueError("K não pode superar a quantidade de outros vértices.")
    origem = grafo.obter_vertice(identificador)
    candidatos: list[tuple[float, int, str]] = []
    for indice, vertice in enumerate(vertices):
        if vertice.identificador == identificador:
            continue
        try:
            distancia = distancia_euclidiana(origem.ponto, vertice.ponto)
        except OverflowError as erro:
            raise ValueError("A distância entre vértices não é finita.") from erro
        if not isfinite(distancia) or distancia <= 0:
            raise ValueError("A distância entre vértices deve ser positiva.")
        candidatos.append((distancia, indice, vertice.identificador))
    candidatos.sort()
    return tuple(vizinho_id for _, _, vizinho_id in candidatos[:k])


def construir_arestas(grafo: Grafo, mapa: Mapa, k: int) -> int:
    """Conecta pares livres dentre os K candidatos de cada vértice.

    Um conjunto de pares processados evita repetir testes de colisão, inclusive
    para conexões rejeitadas. O conjunto só é consultado, nunca iterado; a ordem
    de processamento vem dos vértices e vizinhos selecionados.
    Retorna a quantidade de arestas novas.
    """
    validar_mapa(mapa)
    _validar_inteiro_positivo(k, "K")
    vertices = grafo.listar_vertices()
    if k > len(vertices) - 1:
        raise ValueError("K não pode superar a quantidade de outros vértices.")
    posicoes = {vertice.identificador: indice
                for indice, vertice in enumerate(vertices)}
    processados: set[tuple[str, str]] = set()
    inseridas = 0
    for vertice in vertices:
        for vizinho in identificar_vizinhos_mais_proximos(
            grafo, vertice.identificador, k
        ):
            if posicoes[vertice.identificador] < posicoes[vizinho]:
                par = (vertice.identificador, vizinho)
            else:
                par = (vizinho, vertice.identificador)
            if par in processados:
                continue
            processados.add(par)
            if grafo.possui_aresta(*par):
                continue
            if segmento_livre(
                vertice.ponto,
                grafo.obter_vertice(vizinho).ponto,
                mapa.obstaculos,
                mapa.largura,
                mapa.altura,
            ) and grafo.adicionar_aresta(*par):
                inseridas += 1
    return inseridas


def validar_prm(grafo: Grafo, mapa: Mapa, configuracao: Configuracao) -> None:
    """Audita quantidade, IDs, pontos e colisões de um PRM construído.

    Reutiliza as validações estruturais de Mapa e Grafo. Não exige conexão de
    S a G nem ausência de vértices isolados.
    """
    validar_mapa(mapa, configuracao)
    grafo.validar_integridade()
    vertices = grafo.listar_vertices()
    if len(vertices) != configuracao.n + 2:
        raise ValueError("O PRM não possui N + 2 vértices.")
    esperados = ("S", *(f"V{indice}" for indice in range(1, configuracao.n + 1)), "G")
    if tuple(vertice.identificador for vertice in vertices) != esperados:
        raise ValueError("Os IDs ou a ordem dos vértices do PRM são inválidos.")
    if vertices[0].ponto != mapa.origem or vertices[-1].ponto != mapa.destino:
        raise ValueError("As coordenadas de S ou G divergem do mapa.")
    # validar_integridade já comprovou a unicidade das coordenadas.
    for vertice in vertices:
        if not ponto_livre(
            vertice.ponto, mapa.obstaculos, mapa.largura, mapa.altura
        ):
            raise ValueError(f"O vértice {vertice.identificador} não está livre.")
    for aresta in grafo.listar_arestas():
        if not segmento_livre(
            grafo.obter_vertice(aresta.origem).ponto,
            grafo.obter_vertice(aresta.destino).ponto,
            mapa.obstaculos,
            mapa.largura,
            mapa.altura,
        ):
            raise ValueError(
                f"A aresta {aresta.origem}-{aresta.destino} tem colisão."
            )


def construir_prm(
    mapa: Mapa,
    configuracao: Configuracao,
    limite_tentativas: int | None = None,
) -> Grafo:
    """Constrói e valida um PRM usando Random local independente do mapa.

    A seed textual ``AEDII-PRM-v1:<seed>`` é estável e não depende de ``hash``.
    Como K e N não participam dela, K não muda as amostras e o resultado com
    N menor é prefixo do resultado com N maior para o mesmo mapa e seed.
    """
    validar_mapa(mapa, configuracao)
    gerador = Random(f"AEDII-PRM-v1:{configuracao.seed}")
    amostras = gerar_amostras(
        mapa, configuracao.n, gerador, limite_tentativas
    )
    grafo = Grafo()
    grafo.adicionar_vertice("S", mapa.origem)
    for indice, ponto in enumerate(amostras, 1):
        grafo.adicionar_vertice(f"V{indice}", ponto)
    grafo.adicionar_vertice("G", mapa.destino)
    construir_arestas(grafo, mapa, configuracao.k)
    validar_prm(grafo, mapa, configuracao)
    return grafo
