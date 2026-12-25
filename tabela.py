"""Gera tabela.md e tabela.csv com a liquidação de cada linha de -3,5 a +3,5.

Uso: python3 tabela.py            (grava os arquivos)
     python3 tabela.py --stdout   (imprime a tabela em Markdown)
"""
import csv
import sys
from pathlib import Path

from handicap_asiatico import RESULTADOS, linhas_validas, settle

DIFS = list(range(-4, 5))


def fmt_linha(f):
    n = float(f)
    texto = f"{abs(n):.2f}".rstrip("0").rstrip(".").replace(".", ",")
    if n > 0:
        return "+" + texto
    if n < 0:
        return "−" + texto
    return "0"


def fmt_dif(d):
    return f"+{d}" if d > 0 else ("−" + str(abs(d)) if d < 0 else "0")


def linhas_tabela():
    for ln in linhas_validas(-3.5, 3.5):
        yield ln, [settle(ln, d).codigo for d in DIFS]


def markdown():
    cab = "| Linha | " + " | ".join(fmt_dif(d) for d in DIFS) + " |"
    sep = "|---|" + "---|" * len(DIFS)
    corpo = [
        f"| {fmt_linha(ln)} | " + " | ".join(cods) + " |" for ln, cods in linhas_tabela()
    ]
    legenda = ", ".join(f"{k} = {v}" for k, v in RESULTADOS.items())
    return "\n".join([cab, sep, *corpo, "", f"Legenda: {legenda}.", ""])


def csv_linhas():
    yield ["linha"] + [str(d) for d in DIFS]
    for ln, cods in linhas_tabela():
        yield [str(float(ln))] + cods


if __name__ == "__main__":
    if "--stdout" in sys.argv:
        print(markdown())
    else:
        pasta = Path(__file__).parent
        (pasta / "tabela.md").write_text(
            "# Tabela de handicap asiático (−3,5 a +3,5)\n\n"
            "Colunas: diferença de gols do time escolhido.\n\n" + markdown(),
            encoding="utf-8",
        )
        with open(pasta / "tabela.csv", "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(csv_linhas())
        print("tabela.md e tabela.csv gravados")
