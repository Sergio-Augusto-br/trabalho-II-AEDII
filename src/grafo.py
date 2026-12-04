"""Grafo simples, não direcionado e ponderado por distância euclidiana.

As consultas preservam a ordem de inserção de vértices e vizinhos. O módulo
cuida da estrutura; o PRM deverá verificar limites e colisões antes de ligar
dois vértices.
"""

from dataclasses import dataclass
from math import isfinite
from numbers import Real
from types import MappingProxyType
from typing import Mapping

from src.geometria import Ponto, distancia_euclidiana


def _validar_identificador(identificador: str) -> None:
    """Exige uma string não vazia e sem espaços nas extremidades."""
    if not isinstance(identificador, str):
        raise TypeError("O identificador deve ser uma string.")
    if not identificador or identificador != identificador.strip():
        raise ValueError("O identificador deve ser não vazio e sem espaços externos.")


@dataclass(frozen=True, slots=True)
class Vertice:
    """Identificador textual e coordenadas imutáveis de um vértice."""

    identificador: str
    ponto: Ponto

    def __post_init__(self) -> None:
        _validar_identificador(self.identificador)
        if not isinstance(self.ponto, Ponto):
            raise TypeError("As coordenadas do vértice devem ser um Ponto.")


@dataclass(frozen=True, slots=True)
class Aresta:
    """Registro imutável de uma conexão não direcionada listada uma vez."""

    origem: str
    destino: str
    peso: float

    def __post_init__(self) -> None:
        """Exige extremos distintos e peso real, finito e positivo."""
        _validar_identificador(self.origem)
        _validar_identificador(self.destino)
        if self.origem == self.destino:
            raise ValueError("Laços não são permitidos.")
        if isinstance(self.peso, bool) or not isinstance(self.peso, Real):
            raise TypeError("O peso deve ser um número real.")
        try:
            finito = isfinite(self.peso)
        except OverflowError as erro:
            raise ValueError("O peso deve ser finito.") from erro
        if not finito or self.peso <= 0:
            raise ValueError("O peso deve ser finito e positivo.")


class Grafo:
    """Lista de adjacência própria com uma entrada por sentido de cada aresta.

    ``obter_vizinhos`` retorna uma visão viva somente leitura. As listagens são
    tuplas estáveis. A auditoria completa é executada apenas quando solicitada.
    """

    def __init__(self) -> None:
        """Cria um grafo vazio; vértices isolados são permitidos."""
        self._vertices: dict[str, Vertice] = {}
        self._adjacencias: dict[str, dict[str, float]] = {}
        self._coordenadas: dict[Ponto, str] = {}
        self._quantidade_arestas = 0

    def adicionar_vertice(self, identificador: str, ponto: Ponto) -> Vertice:
        """Insere um vértice; IDs e coordenadas repetidos geram ValueError.

        IDs como ``S``, ``G`` e ``V1`` são atribuídos pelo chamador. Falhas não
        alteram o grafo.
        """
        vertice = Vertice(identificador, ponto)
        if identificador in self._vertices:
            raise ValueError(f"O identificador {identificador!r} já existe.")
        if ponto in self._coordenadas:
            raise ValueError("As coordenadas já pertencem a outro vértice.")
        self._vertices[identificador] = vertice
        self._adjacencias[identificador] = {}
        self._coordenadas[ponto] = identificador
        return vertice

    def obter_vertice(self, identificador: str) -> Vertice:
        """Retorna o vértice imutável; lança KeyError se ausente."""
        return self._vertices[identificador]

    def possui_vertice(self, identificador: str) -> bool:
        """Informa se o identificador pertence ao grafo."""
        return identificador in self._vertices

    def listar_vertices(self) -> tuple[Vertice, ...]:
        """Retorna os vértices na ordem de inserção."""
        return tuple(self._vertices.values())

    def quantidade_vertices(self) -> int:
        """Conta os vértices, inclusive os isolados."""
        return len(self._vertices)

    def adicionar_aresta(self, origem: str, destino: str) -> bool:
        """Conecta dois vértices; retorna True se inserida e False se já existe.

        Extremos ausentes lançam KeyError. Laços e distâncias inválidas lançam
        ValueError. Uma duplicação, mesmo invertida, não altera peso ou contagem.
        """
        vertice_origem = self._vertices[origem]
        vertice_destino = self._vertices[destino]
        if origem == destino:
            raise ValueError("Laços não são permitidos.")
        vizinhos_origem = self._adjacencias[origem]
        vizinhos_destino = self._adjacencias[destino]
        if destino in vizinhos_origem or origem in vizinhos_destino:
            if (destino not in vizinhos_origem
                    or origem not in vizinhos_destino
                    or vizinhos_origem[destino] != vizinhos_destino[origem]):
                raise ValueError("A conexão existente não é recíproca.")
            return False
        try:
            peso = distancia_euclidiana(vertice_origem.ponto, vertice_destino.ponto)
        except OverflowError as erro:
            raise ValueError("A distância da aresta não é finita.") from erro
        if not isfinite(peso) or peso <= 0:
            raise ValueError("A distância da aresta deve ser finita e positiva.")
        vizinhos_origem[destino] = peso
        vizinhos_destino[origem] = peso
        self._quantidade_arestas += 1
        return True

    def possui_aresta(self, origem: str, destino: str) -> bool:
        """Informa se há conexão; origem ausente resulta em False."""
        return destino in self._adjacencias.get(origem, {})

    def obter_peso(self, origem: str, destino: str) -> float:
        """Retorna o peso da conexão; lança KeyError se ela não existir."""
        return self._adjacencias[origem][destino]

    def obter_vizinhos(self, identificador: str) -> Mapping[str, float]:
        """Retorna visão viva somente leitura na ordem de inserção.

        Lança KeyError para vértice ausente. Para congelar a consulta, use
        ``tuple(grafo.obter_vizinhos(id).items())``.
        """
        return MappingProxyType(self._adjacencias[identificador])

    def listar_arestas(self) -> tuple[Aresta, ...]:
        """Lista cada conexão uma vez, pela ordem dos vértices e vizinhos.

        O primeiro extremo é o vértice inserido antes do segundo.
        """
        ordem = {identificador: indice
                 for indice, identificador in enumerate(self._vertices)}
        return tuple(
            Aresta(origem, destino, peso)
            for origem, vizinhos in self._adjacencias.items()
            for destino, peso in vizinhos.items()
            if ordem[origem] < ordem[destino]
        )

    def quantidade_arestas(self) -> int:
        """Conta conexões não direcionadas uma única vez."""
        return self._quantidade_arestas

    def grau(self, identificador: str) -> int:
        """Conta vizinhos; lança KeyError se o vértice não existir."""
        return len(self._adjacencias[identificador])

    def grau_medio(self) -> float:
        """Calcula 2E/V; para o grafo vazio convenciona-se 0.0."""
        if not self._vertices:
            return 0.0
        return 2 * self._quantidade_arestas / len(self._vertices)

    def validar_integridade(self) -> None:
        """Audita índices, reciprocidade, pesos e contagem; lança ValueError.

        Use após construir um grafo ou antes de consumir seus resultados. A
        auditoria percorre toda a estrutura e não é executada a cada inserção.
        """
        if self._vertices.keys() != self._adjacencias.keys():
            raise ValueError("Vértices e lista de adjacência não correspondem.")
        if len(self._coordenadas) != len(self._vertices):
            raise ValueError("O índice de coordenadas não corresponde aos vértices.")
        if type(self._quantidade_arestas) is not int or self._quantidade_arestas < 0:
            raise ValueError("A contagem de arestas é inválida.")
        for identificador, vertice in self._vertices.items():
            try:
                _validar_identificador(identificador)
            except (TypeError, ValueError) as erro:
                raise ValueError("Existe identificador inválido no grafo.") from erro
            if (not isinstance(vertice, Vertice)
                    or vertice.identificador != identificador
                    or not isinstance(vertice.ponto, Ponto)
                    or self._coordenadas.get(vertice.ponto) != identificador):
                raise ValueError("O cadastro de vértices é inconsistente.")
        soma_graus = 0
        for origem, vizinhos in self._adjacencias.items():
            if not isinstance(vizinhos, dict):
                raise ValueError("A lista de vizinhos é inválida.")
            soma_graus += len(vizinhos)
            for destino, peso in vizinhos.items():
                if origem == destino:
                    raise ValueError("Existe um laço no grafo.")
                if destino not in self._vertices:
                    raise ValueError("Uma aresta aponta para vértice inexistente.")
                if (not isinstance(peso, (int, float)) or isinstance(peso, bool)
                        or not isfinite(peso) or peso <= 0):
                    raise ValueError("Existe peso inválido no grafo.")
                if self._adjacencias[destino].get(origem) != peso:
                    raise ValueError("Uma conexão não possui peso recíproco igual.")
                try:
                    distancia = distancia_euclidiana(
                        self._vertices[origem].ponto,
                        self._vertices[destino].ponto,
                    )
                except OverflowError as erro:
                    raise ValueError(
                        "Existe distância não finita no grafo."
                    ) from erro
                if not isfinite(distancia) or peso != distancia:
                    raise ValueError(
                        "O peso não corresponde à distância euclidiana."
                    )
        # Cada aresta simples aparece em exatamente duas listas recíprocas.
        if soma_graus != 2 * self._quantidade_arestas:
            raise ValueError("A soma dos graus difere do dobro das arestas.")
