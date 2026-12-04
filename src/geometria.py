"""Geometria contínua em duas dimensões para um robô pontual.

Os limites do ambiente e as bordas dos obstáculos são inclusivos. Um
segmento que apenas toca um obstáculo também é considerado em colisão.
As comparações usam os valores de ponto flutuante recebidos, sem ampliar
artificialmente os obstáculos com uma tolerância.
"""

from dataclasses import dataclass
from math import hypot, isfinite
from numbers import Real
from typing import Iterable


def validar_numero_finito(valor: Real, nome: str) -> None:
    """Exige um número real finito e rejeita booleanos."""
    if isinstance(valor, bool) or not isinstance(valor, Real):
        raise TypeError(f"{nome} deve ser um número real, sem booleanos.")
    try:
        finito = isfinite(valor)
    except OverflowError as erro:
        raise ValueError(f"{nome} deve ser finito.") from erro
    if not finito:
        raise ValueError(f"{nome} deve ser finito.")


@dataclass(frozen=True, slots=True)
class Ponto:
    """Ponto no plano cartesiano, com coordenadas reais finitas."""

    x: Real
    y: Real

    def __post_init__(self) -> None:
        validar_numero_finito(self.x, "x do ponto")
        validar_numero_finito(self.y, "y do ponto")


@dataclass(frozen=True, slots=True)
class Retangulo:
    """Obstáculo alinhado aos eixos; (x, y) é o canto inferior esquerdo."""

    x: Real
    y: Real
    largura: Real
    altura: Real

    def __post_init__(self) -> None:
        for nome in ("x", "y", "largura", "altura"):
            validar_numero_finito(getattr(self, nome), nome)
        if self.largura <= 0 or self.altura <= 0:
            raise ValueError(
                "A largura e a altura do retângulo devem ser positivas."
            )


def distancia_euclidiana(ponto_a: Ponto, ponto_b: Ponto) -> float:
    """Calcula a norma do deslocamento entre dois pontos."""
    return hypot(ponto_b.x - ponto_a.x, ponto_b.y - ponto_a.y)


def ponto_dentro_dos_limites(
    ponto: Ponto, largura: Real, altura: Real
) -> bool:
    """Verifica 0 <= x <= largura e 0 <= y <= altura."""
    validar_numero_finito(largura, "largura do ambiente")
    validar_numero_finito(altura, "altura do ambiente")
    if largura <= 0 or altura <= 0:
        raise ValueError("As dimensões do ambiente devem ser positivas.")
    return 0 <= ponto.x <= largura and 0 <= ponto.y <= altura


def ponto_em_retangulo(ponto: Ponto, retangulo: Retangulo) -> bool:
    """Inclui interior, bordas e vértices do obstáculo."""
    return (
        retangulo.x <= ponto.x <= retangulo.x + retangulo.largura
        and retangulo.y <= ponto.y <= retangulo.y + retangulo.altura
    )


def ponto_livre(
    ponto: Ponto,
    obstaculos: Iterable[Retangulo],
    largura: Real,
    altura: Real,
) -> bool:
    """Exige que o ponto esteja no ambiente e fora de todos os obstáculos."""
    return ponto_dentro_dos_limites(ponto, largura, altura) and not any(
        ponto_em_retangulo(ponto, obstaculo) for obstaculo in obstaculos
    )


def segmento_intersecta_retangulo(
    ponto_a: Ponto, ponto_b: Ponto, retangulo: Retangulo
) -> bool:
    """Recorta o segmento pelos intervalos fechados de x e y do retângulo.

    Parametrizamos P(t) = A + t(B - A), com 0 <= t <= 1. Cada eixo
    restringe o intervalo possível de t. Se a interseção dos intervalos
    continuar não vazia, há colisão, inclusive em tangências. Para um
    eixo paralelo, a coordenada constante deve pertencer ao intervalo
    fechado do retângulo. Isso também cobre segmentos degenerados.
    """
    # Uma ordem fixa dos extremos dá o mesmo cálculo ao inverter A e B.
    if (ponto_b.x, ponto_b.y) < (ponto_a.x, ponto_a.y):
        ponto_a, ponto_b = ponto_b, ponto_a

    entrada = 0.0
    saida = 1.0
    eixos = (
        (ponto_a.x, ponto_b.x - ponto_a.x, retangulo.x,
         retangulo.x + retangulo.largura),
        (ponto_a.y, ponto_b.y - ponto_a.y, retangulo.y,
         retangulo.y + retangulo.altura),
    )

    for inicio, deslocamento, minimo, maximo in eixos:
        if deslocamento == 0:
            if inicio < minimo or inicio > maximo:
                return False
            continue

        primeiro = (minimo - inicio) / deslocamento
        segundo = (maximo - inicio) / deslocamento
        if primeiro > segundo:
            primeiro, segundo = segundo, primeiro
        entrada = max(entrada, primeiro)
        saida = min(saida, segundo)
        if entrada > saida:
            return False
    return True


def segmento_livre(
    ponto_a: Ponto,
    ponto_b: Ponto,
    obstaculos: Iterable[Retangulo],
    largura: Real,
    altura: Real,
) -> bool:
    """Verifica limites dos extremos e ausência de colisões no segmento.

    O ambiente é convexo; por isso, se os dois extremos estão dentro do
    retângulo do ambiente, todo o segmento também está.
    """
    if not ponto_dentro_dos_limites(ponto_a, largura, altura):
        return False
    if not ponto_dentro_dos_limites(ponto_b, largura, altura):
        return False
    return not any(
        segmento_intersecta_retangulo(ponto_a, ponto_b, obstaculo)
        for obstaculo in obstaculos
    )
