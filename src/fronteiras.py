"""Fronteiras FIFO, LIFO e de menor custo para buscas no grafo."""

from collections import deque
from heapq import heappop, heappush
from itertools import count
from math import isfinite
from numbers import Real
from typing import Generic, TypeVar


T = TypeVar("T")


class FronteiraFIFO(Generic[T]):
    """Fila que remove primeiro o item inserido há mais tempo."""

    def __init__(self) -> None:
        """Inicializa uma fila vazia."""
        self._itens: deque[T] = deque()

    def adicionar(self, item: T) -> None:
        """Coloca um item no fim da fila."""
        self._itens.append(item)

    def remover(self) -> T:
        """Retira o item mais antigo; lança IndexError se vazia."""
        return self._itens.popleft()

    def esta_vazia(self) -> bool:
        """Informa se não há itens pendentes."""
        return not self._itens


class FronteiraLIFO(Generic[T]):
    """Pilha que remove primeiro o item inserido por último."""

    def __init__(self) -> None:
        """Inicializa uma pilha vazia."""
        self._itens: list[T] = []

    def adicionar(self, item: T) -> None:
        """Coloca um item no topo da pilha."""
        self._itens.append(item)

    def remover(self) -> T:
        """Retira o item do topo; lança IndexError se vazia."""
        return self._itens.pop()

    def esta_vazia(self) -> bool:
        """Informa se não há itens pendentes."""
        return not self._itens


class FronteiraPrioridade:
    """Heap mínimo; empates de custo respeitam a ordem de inserção."""

    def __init__(self) -> None:
        """Inicializa um heap vazio e seu contador de desempate."""
        self._itens: list[tuple[float, int, str]] = []
        self._sequencia = count()

    def adicionar(self, identificador: str, custo: float) -> None:
        """Insere ID com custo finito e não negativo."""
        if isinstance(custo, bool) or not isinstance(custo, Real):
            raise TypeError("O custo da prioridade deve ser um número real.")
        try:
            finito = isfinite(custo)
        except OverflowError as erro:
            raise ValueError("O custo da prioridade deve ser finito.") from erro
        if not finito or custo < 0:
            raise ValueError("O custo da prioridade deve ser finito e não negativo.")
        heappush(self._itens, (custo, next(self._sequencia), identificador))

    def remover(self) -> tuple[float, str]:
        """Retira o menor custo; lança IndexError se vazia."""
        custo, _, identificador = heappop(self._itens)
        return custo, identificador

    def esta_vazia(self) -> bool:
        """Informa se não há itens pendentes."""
        return not self._itens
