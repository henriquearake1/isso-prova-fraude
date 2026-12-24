"""Refaz a simulacao da NPE 93 do Made (Brenck, Klein e Stumm, 07/12/2026) com os dados do RPF 2026/1.

Uso: python replica_npe93.py <rpf2026_1.csv>

Equacoes da nota (p. 4-5):
  (1) dY_t = m * dG_t
  (2) dT_t / T_t = eps * dY_t / Y_t ; so lam (0,70) de dT melhora o primario
  (3 mod.) b_t = b_{t-1}(1+r_t)/(1+g_t) + (G_t - T_t)/Y_t + gap_t, com r_t real do Tesouro e gap_t do cenario-base

Duas leituras do multiplicador:
  "nivel":   o PIB fica m*dG_t acima do cenario-base no ano t (efeito sobre o nivel, sem acumular)
  "acumula": o efeito de cada ano se soma ao dos anos anteriores (m*soma de dG ate t)
E um cenario com reacao dos juros: a taxa real da divida sobe 'dr' pontos por ano, a partir de 2027.
"""
import csv, sys

def ler(caminho):
    d = {}
    with open(caminho, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f, delimiter=";"):
            d[row["id"]] = {a: float(row[str(a)].replace(",", ".")) for a in range(2025, 2031) if row.get(str(a))}
    return d

D = ler(sys.argv[1])
anos = list(range(2025, 2031))
# indice de precos (deflator do PIB), base 2025 = 1
P = {2025: 1.0}
for a in anos[1:]:
    P[a] = P[a - 1] * (1 + D["deflator_pib"][a] / 100)
Y = {a: D["pib_nominal"][a] / P[a] for a in anos}                 # PIB real, R$ bi de 2025
T = {a: D["receita_liquida"][a] / P[a] for a in anos}
Gt = {a: D["despesa_primaria_total"][a] / P[a] for a in anos}
PB = {a: D["primario_gc_rs"][a] / P[a] for a in anos}            # primario do Governo Central
b_tes = {a: D["dbgg_pib"][a] / 100 for a in anos}
r = {a: D["taxa_implicita_real_dbgg"][a] / 100 for a in anos}
g = {a: Y[a] / Y[a - 1] - 1 for a in anos[1:]}

# gap da eq. (4): divida do Tesouro menos a aproximada com os dados-base
gap = {}
for a in anos[1:]:
    aprox = b_tes[a - 1] * (1 + r[a]) / (1 + g[a]) - PB[a] / Y[a]
    gap[a] = b_tes[a] - aprox

# espaco fiscal adicional (limite de 2026 em R$ de 2025; RLA do relatorio, Tab. 12)
L2026 = D["limite_de_gastos"][2026] / P[2026]
RLA = {2027: 4.1, 2028: 7.6, 2029: 5.9, 2030: 5.4}
def espaco(teto):
    base = sim = L2026; dG = {}
    for a in range(2027, 2031):
        base *= 1.025
        sim *= 1 + min(0.9 * RLA[a], teto) / 100
        dG[a] = sim - base
    return dG

def simula(teto, m, eps=1.0, lam=0.7, modo="nivel", dr=0.0):
    dG = espaco(teto)
    b = b_tes[2026]; Yprev = Y[2026]; acum = 0.0; out = {}
    for a in range(2027, 2031):
        acum += dG[a]
        dY = m * (acum if modo == "acumula" else dG[a])
        Yn = Y[a] + dY
        dT = eps * T[a] * dY / Y[a]
        pb = PB[a] - dG[a] + lam * dT
        gn = Yn / Yprev - 1
        b = b * (1 + r[a] + dr) / (1 + gn) - pb / Yn + gap[a]
        desp = (Gt[a] + dG[a] + (1 - lam) * dT) / Yn
        out[a] = dict(b=100 * b, g=100 * gn, pb=100 * pb / Yn, desp=100 * desp, dG=dG[a], dGpib=100 * dG[a] / Y[a])
        Yprev = Yn
    return out

if __name__ == "__main__":
    print("Base 2030 (Tesouro): divida %.2f, cresc. %.2f, primario %.2f, despesa %.2f"
          % (100 * b_tes[2030], 100 * g[2030], 100 * PB[2030] / Y[2030], 100 * Gt[2030] / Y[2030]))
    made = {(3, 2.4): (87.30, 2.85, 1.03, 18.55), (4, 2.4): (86.97, 3.28, 0.61, 18.90),
            (3, 1.0): (87.89, 2.73, 0.97, 18.64), (3, 1.5): (87.68, 2.77, 0.99, 18.61),
            (3, 2.0): (87.47, 2.82, 1.01, 18.57), (4, 1.0): (88.63, 2.91, 0.41, 19.16),
            (4, 1.5): (88.03, 3.04, 0.49, 19.07), (4, 2.0): (87.44, 3.18, 0.56, 18.97)}
    for modo in ("nivel", "acumula"):
        print(f"\nLeitura '{modo}' do multiplicador (2030: divida, crescimento, primario, despesa)  [Made, Tabela 1]")
        for (teto, m), ref in made.items():
            o = simula(teto, m, modo=modo)[2030]
            print(f"  teto {teto}%  m={m}:  {o['b']:6.2f} {o['g']:5.2f} {o['pb']:5.2f} {o['desp']:6.2f}   [{ref[0]:.2f} {ref[1]:.2f} {ref[2]:.2f} {ref[3]:.2f}]")
    print("\nEspaco adicional (R$ bi de 2025 e % do PIB):")
    for teto in (3, 4):
        e = simula(teto, 2.4)
        print(f"  teto {teto}%: " + "; ".join(f"{a}: {e[a]['dG']:.1f} ({e[a]['dGpib']:.2f}%)" for a in e))
