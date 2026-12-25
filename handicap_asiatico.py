"""Liquidação de apostas de handicap asiático.

A linha é a do time escolhido e a diferença de gols é a desse mesmo time
(gols feitos menos gols sofridos). Todas as contas usam frações exatas.
"""
from dataclasses import dataclass
from fractions import Fraction

__all__ = ["Liquidacao", "RESULTADOS", "settle", "lucro", "linhas_validas"]

# Código curto de cada resultado, na ordem do melhor para o pior.
RESULTADOS = {
    "V": "vitória",
    "MV": "meia vitória",
    "D": "devolução",
    "MP": "meia perda",
    "P": "perda",
}

_QUARTO = Fraction(1, 4)
_MEIO = Fraction(1, 2)


@dataclass(frozen=True)
class Liquidacao:
    """Resultado de uma aposta liquidada.

    ganho: parte da stake que ganha (0 a 1).
    devolvida: parte da stake devolvida sem lucro nem perda.
    perdida: parte da stake perdida.
    As três somam 1.
    """

    ganho: Fraction
    devolvida: Fraction
    perdida: Fraction

    @property
    def codigo(self) -> str:
        if self.ganho == 1:
            return "V"
        if self.perdida == 1:
            return "P"
        if self.devolvida == 1:
            return "D"
        if self.ganho == _MEIO:
            return "MV"
        return "MP"

    @property
    def nome(self) -> str:
        return RESULTADOS[self.codigo]


def _para_fracao(valor, nome, decimal=False):
    if isinstance(valor, bool):
        raise TypeError(f"{nome} precisa ser número, não bool")
    if isinstance(valor, Fraction):
        return valor
    if isinstance(valor, int):
        return Fraction(valor)
    if isinstance(valor, float):
        if valor != valor or valor in (float("inf"), float("-inf")):
            raise ValueError(f"{nome} precisa ser finito")
        return Fraction(repr(valor)) if decimal else Fraction(valor)
    raise TypeError(f"{nome} precisa ser int, float ou Fraction")


def _linha(line):
    f = _para_fracao(line, "line")
    if (f * 4).denominator != 1:
        raise ValueError(
            f"linha inválida: {line}. Use múltiplos de 0,25 (0, 0,25, 0,5, 0,75, 1...)"
        )
    return f


def _meia_linha(diff, linha):
    """Liquida uma linha inteira ou de meio gol. Devolve -1, 0 ou 1."""
    x = diff + linha
    return (x > 0) - (x < 0)


def settle(line, goal_diff):
    """Liquida uma aposta de handicap asiático.

    line: handicap do time escolhido (por exemplo -0.75 ou +1.5).
    goal_diff: gols do time escolhido menos gols do adversário (inteiro).

    Linhas de quarto (±0,25 e ±0,75) dividem a stake em duas metades
    apostadas nas linhas vizinhas.
    """
    linha = _linha(line)
    if isinstance(goal_diff, bool) or not isinstance(goal_diff, int):
        raise TypeError("goal_diff precisa ser inteiro")

    if (linha * 2).denominator == 1:
        partes = [(linha, Fraction(1))]
    else:
        partes = [(linha - _QUARTO, _MEIO), (linha + _QUARTO, _MEIO)]

    ganho = devolvida = perdida = Fraction(0)
    for l, peso in partes:
        r = _meia_linha(goal_diff, l)
        if r > 0:
            ganho += peso
        elif r < 0:
            perdida += peso
        else:
            devolvida += peso
    return Liquidacao(ganho, devolvida, perdida)


def lucro(line, goal_diff, odds, stake=1):
    """Lucro líquido da aposta com odd decimal (negativo é perda).

    Em meia vitória, metade da stake paga a odd e a outra metade volta.
    """
    odd = _para_fracao(odds, "odds", decimal=True)
    if odd <= 1:
        raise ValueError("odd decimal precisa ser maior que 1")
    s = _para_fracao(stake, "stake", decimal=True)
    if s < 0:
        raise ValueError("stake não pode ser negativa")
    liq = settle(line, goal_diff)
    return s * (liq.ganho * (odd - 1) - liq.perdida)


def linhas_validas(minimo=-3.5, maximo=3.5):
    """Todas as linhas em passos de 0,25 entre minimo e maximo, inclusive."""
    a = int(_linha(minimo) * 4)
    b = int(_linha(maximo) * 4)
    return [Fraction(i, 4) for i in range(a, b + 1)]
