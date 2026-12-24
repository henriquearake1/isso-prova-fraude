"""Acrescenta a reacao dos juros ao modelo da NPE 93 (replica_npe93.py).

Uso: python juros_npe93.py <rpf2026_1.csv>

Conversao Selic -> taxa implicita da divida: pelo BC (nota de 30/11/2026, base out/2026), 1 ponto de Selic por
12 meses custa R$ 66,0 bi, 0,49% do PIB, numa divida bruta de 83,7% do PIB. Logo, 1 ponto de Selic sobe a taxa
implicita da DBGG em cerca de 0,49/83,7 = 0,59 ponto (a parte da divida que acompanha a Selic).
"""
import sys
sys.argv = sys.argv[:2]
from replica_npe93 import simula, b_tes

K = 0.49 / 83.7  # ponto de taxa implicita por ponto de Selic

def divida2030(teto, m, selic=0.0):
    return simula(teto, m, dr=K * selic)[2030]["b"]

def empate(teto, m):
    lo, hi = 0.0, 5.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if divida2030(teto, m, mid) < 100 * b_tes[2030]:
            lo = mid
        else:
            hi = mid
    return lo

base = 100 * b_tes[2030]
print(f"Tesouro, divida/PIB em 2030: {base:.2f}%   (K = {K:.4f} ponto de taxa por ponto de Selic)\n")
for teto in (3, 4):
    for m in (2.4, 2.0, 1.7, 1.0, 0.6):
        linha = [f"teto {teto}% m={m}: sem reacao {divida2030(teto, m) - base:+.2f}"]
        for s in (0.25, 0.5, 1.0):
            linha.append(f"Selic +{s}: {divida2030(teto, m, s) - base:+.2f}")
        print("  " + "; ".join(linha))
    print(f"  -> com m=2,4, a vantagem some com a Selic {empate(teto, 2.4):.2f} ponto mais alta de 2027 a 2030\n")
