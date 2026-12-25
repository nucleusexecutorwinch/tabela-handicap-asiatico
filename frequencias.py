"""Exemplo: diferenças de gols do mandante no Brasileirão 2026 e o que cada linha teria pago.

Uso: python3 frequencias.py [caminho.json]
Fonte dos jogos: dados/serie-a-2026.json (cópia do JSON do Simulador do Brasileirão).
"""
import json
import sys
from collections import Counter
from pathlib import Path

from handicap_asiatico import RESULTADOS, settle

ARQ = Path(__file__).parent / "dados" / "serie-a-2026.json"
LINHAS_EXEMPLO = [-1.5, -1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 1]


def diferencas(caminho=ARQ):
    dados = json.loads(Path(caminho).read_text(encoding="utf-8"))
    return [j["gols_casa"] - j["gols_fora"] for j in dados["jogos"]]


def frequencia(difs):
    return dict(sorted(Counter(difs).items()))


def distribuicao(difs, linha):
    c = Counter(settle(linha, d).codigo for d in difs)
    return {k: c.get(k, 0) for k in RESULTADOS}


def main(caminho=ARQ):
    difs = diferencas(caminho)
    n = len(difs)
    print(f"Jogos: {n}")
    print("Diferença de gols do mandante (casa - fora):")
    for d, q in frequencia(difs).items():
        print(f"  {d:+d}: {q:3d} jogos ({q / n:6.1%})")
    print("\nResultado da aposta no mandante por linha:")
    print("linha  " + "  ".join(f"{k:>3}" for k in RESULTADOS))
    for ln in LINHAS_EXEMPLO:
        dist = distribuicao(difs, ln)
        print(f"{ln:+5.2f}  " + "  ".join(f"{v:3d}" for v in dist.values()))


if __name__ == "__main__":
    main(*sys.argv[1:2])
