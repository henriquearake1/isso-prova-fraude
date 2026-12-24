"""Estende a replica da NPE 93 (replica_npe93.py) ate 2036, com a mesma regra mantida depois de 2030.

Uso: python replica_2036.py <RPF-2026-1-anexo-estatistico.xlsx>
Le as Tabelas 1 a 3 do anexo pelo rotulo da linha (coluna A) e pelos anos da linha de cabecalho.
RLA (t-1) e crescimento do limite na regra atual: Tabela 12 do RPF 2026/1, p. 31.
Mesmas equacoes da nota: dY = m dG (nivel); dT = eps T dY/Y; primario = PB - dG + lam dT;
b_t = b_{t-1}(1+r)/(1+g) - pb/Y + gap, com r real e gap do cenario-base do Tesouro.
"""
import sys
import openpyxl

wb = openpyxl.load_workbook(sys.argv[1], data_only=True, read_only=True)
anos = list(range(2025, 2037))

def linha(aba, rotulo):
    ws = wb[aba]
    rows = list(ws.iter_rows(values_only=True))
    cab = None
    for r in rows[:6]:
        if r and any(isinstance(v, (int, float)) and v == 2025 for v in r):
            cab = r; break
    achadas = [r for r in rows if r and isinstance(r[0], str) and r[0].strip().startswith(rotulo)]
    assert len(achadas) == 1, (aba, rotulo, len(achadas))
    r = achadas[0]
    return {int(cab[i]): float(r[i]) for i in range(len(cab)) if isinstance(cab[i], (int, float)) and 2025 <= cab[i] <= 2036}

rec = linha("Tabela 1", "3. RECEITA LÍQUIDA")
desp = linha("Tabela 1", "4. DESPESA PRIMÁRIA TOTAL")
prim = linha("Tabela 1", "5. RESULTADO PRIMÁRIO GOVERNO CENTRAL")
lim = linha("Tabela 1", "LIMITE DE GASTOS")
timp = linha("Tabela 1", "Dívida bruta do governo geral (% a.a.)")
bpib = linha("Tabela 2", "13. DÍVIDA BRUTA DO GOVERNO GERAL")
pib = linha("Tabela 3", "PIB (R$ bilhões)")
defl = linha("Tabela 3", "Deflator do PIB")

P = {2025: 1.0}
for a in anos[1:]:
    P[a] = P[a - 1] * (1 + defl[a] / 100)
Y = {a: pib[a] / P[a] for a in anos}
T = {a: rec[a] / P[a] for a in anos}
PB = {a: prim[a] / P[a] for a in anos}
b_tes = {a: bpib[a] / 100 for a in anos}
r = {a: (1 + timp[a] / 100) / (1 + defl[a] / 100) - 1 for a in anos}
g = {a: Y[a] / Y[a - 1] - 1 for a in anos[1:]}
gap = {a: b_tes[a] - (b_tes[a - 1] * (1 + r[a]) / (1 + g[a]) - PB[a] / Y[a]) for a in anos[1:]}

RLA = dict(zip(range(2027, 2037), [4.1, 7.6, 5.9, 5.4, 5.3, 4.9, 4.2, 2.6, 1.6, 2.0]))
LIM_ATUAL = dict(zip(range(2027, 2037), [2.5, 2.5, 2.5, 2.5, 2.5, 2.5, 2.5, 1.8, 1.1, 1.4]))
L2026 = lim[2026] / P[2026]

def simula(teto, m, eps=1.0, lam=0.7, fim=2036):
    base = sim = L2026; b = b_tes[2026]; Yprev = Y[2026]; out = {}
    for a in range(2027, fim + 1):
        base *= 1 + LIM_ATUAL[a] / 100
        sim *= 1 + min(0.9 * RLA[a], teto) / 100
        dG = sim - base
        dY = m * dG
        Yn = Y[a] + dY
        dT = eps * T[a] * dY / Y[a]
        pb = PB[a] - dG + lam * dT
        b = b * (1 + r[a]) / (1 + Yn / Yprev - 1) - pb / Yn + gap[a]
        out[a] = (100 * b, 100 * b - 100 * b_tes[a], 100 * dG / Y[a])
        Yprev = Yn
    return out

def neutro(teto, ano):
    lo, hi = 0.0, 15.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if simula(teto, mid)[ano][1] > 0: lo = mid
        else: hi = mid
    return lo

print("Tesouro, divida/PIB:", " ".join(f"{a}:{100*b_tes[a]:.2f}" for a in range(2027, 2037)))
for teto in (3, 4):
    for m in (2.4, 1.0):
        o = simula(teto, m)
        print(f"teto {teto}% m={m}: " + " ".join(f"{a}:{o[a][0]:.2f}({o[a][1]:+.2f})" for a in range(2027, 2037)))
        print("   investimento extra (% PIB): " + " ".join(f"{a}:{o[a][2]:.2f}" for a in range(2027, 2037)))
    print(f"teto {teto}%: multiplicador que empata com o Tesouro em 2030 = {neutro(teto, 2030):.2f}; em 2036 = {neutro(teto, 2036):.2f}")
