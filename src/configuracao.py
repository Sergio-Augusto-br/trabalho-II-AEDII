"""Parâmetros validados do ambiente acadêmico e do futuro PRM."""

from dataclasses import dataclass
from numbers import Real

from .geometria import Ponto, ponto_dentro_dos_limites, validar_numero_finito


def _validar_inteiro(valor: int, nome: str, minimo: int | None = None) -> None:
    """Rejeita booleanos e aplica um limite inferior quando solicitado."""
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise TypeError(f"{nome} deve ser um número inteiro, sem booleanos.")
    if minimo is not None and valor < minimo:
        raise ValueError(f"{nome} deve ser maior ou igual a {minimo}.")


def _normalizar_ponto(
    valor: Ponto | tuple[Real, Real], nome: str
) -> Ponto:
    """Aceita Ponto ou par (x, y) e mantém uma representação uniforme."""
    if isinstance(valor, Ponto):
        return valor
    if not isinstance(valor, tuple) or len(valor) != 2:
        raise TypeError(f"{nome} deve ser um Ponto ou uma tupla (x, y).")
    try:
        return Ponto(*valor)
    except (TypeError, ValueError) as erro:
        raise type(erro)(f"{nome}: {erro}") from erro


@dataclass(frozen=True, slots=True)
class Configuracao:
    """Configuração de uma execução no ambiente fixo de 100 × 100."""

    largura: Real = 100
    altura: Real = 100
    seed: int = 101
    quantidade_obstaculos: int = 10
    dimensao_minima_obstaculos: Real = 8
    dimensao_maxima_obstaculos: Real = 20
    origem: Ponto | tuple[Real, Real] = Ponto(5, 5)
    destino: Ponto | tuple[Real, Real] = Ponto(95, 95)
    n: int = 100
    k: int = 5

    def __post_init__(self) -> None:
        validar_numero_finito(self.largura, "largura do ambiente")
        validar_numero_finito(self.altura, "altura do ambiente")
        if self.largura <= 0 or self.altura <= 0:
            raise ValueError("As dimensões do ambiente devem ser positivas.")
        if self.largura != 100 or self.altura != 100:
            raise ValueError("O ambiente acadêmico deve medir 100 × 100.")

        _validar_inteiro(self.seed, "seed")
        _validar_inteiro(
            self.quantidade_obstaculos, "quantidade de obstáculos", 0
        )
        for nome in (
            "dimensao_minima_obstaculos",
            "dimensao_maxima_obstaculos",
        ):
            valor = getattr(self, nome)
            validar_numero_finito(valor, nome)
            if valor <= 0:
                raise ValueError(f"{nome} deve ser positiva.")
        if self.dimensao_minima_obstaculos > self.dimensao_maxima_obstaculos:
            raise ValueError(
                "A dimensão mínima dos obstáculos não pode superar a máxima."
            )
        if (
            self.dimensao_maxima_obstaculos > self.largura
            or self.dimensao_maxima_obstaculos > self.altura
        ):
            raise ValueError(
                "As dimensões dos obstáculos devem caber no ambiente."
            )

        origem = _normalizar_ponto(self.origem, "origem")
        destino = _normalizar_ponto(self.destino, "destino")
        if not ponto_dentro_dos_limites(origem, self.largura, self.altura):
            raise ValueError("A origem deve estar dentro do ambiente.")
        if not ponto_dentro_dos_limites(destino, self.largura, self.altura):
            raise ValueError("O destino deve estar dentro do ambiente.")
        if origem == destino:
            raise ValueError("A origem e o destino devem ser distintos.")
        object.__setattr__(self, "origem", origem)
        object.__setattr__(self, "destino", destino)

        _validar_inteiro(self.n, "N", 1)
        _validar_inteiro(self.k, "K", 1)
        if self.k > self.n + 1:
            raise ValueError(
                "K não pode superar N + 1 vizinhos distintos por vértice."
            )
