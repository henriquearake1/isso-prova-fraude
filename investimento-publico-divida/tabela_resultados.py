"""Grade de resultados do modelo da NPE 93 refeito (replica_npe93.py), com reacao opcional dos juros.

Uso: python tabela_resultados.py dados/rpf2026_1.csv resultados_npe93.csv
Colunas: teto, multiplicador, selic_a_mais (pontos, 2027-2030), ano, divida_pib, dif_divida_vs_tesouro,
crescimento_pib, primario_pib, despesa_pib, investimento_extra_rs_bi_2025, investimento_extra_pib.
"""
import csv, sys
saida = sys.argv[2]
sys.argv = sys.argv[:2]
from replica_npe93 import simula, b_tes

K = 0.49 / 83.7  # ponto de taxa implicita da DBGG por ponto de Selic (BC, nota de 30/11/2026)
with open(saida, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["teto_pct", "multiplicador", "selic_a_mais_pp", "ano", "divida_pib", "dif_divida_vs_tesouro_pp",
                "crescimento_pib", "primario_pib", "despesa_pib", "investimento_extra_rs_bi_2025", "investimento_extra_pib"])
    fmt = lambda x: f"{x:.2f}".replace(".", ",")
    for teto in (3, 4):
        for m in (2.4, 2.0, 1.7, 1.5, 1.0, 0.6):
            for s in (0.0, 0.25, 0.5, 1.0):
                for ano, o in simula(teto, m, dr=K * s).items():
                    w.writerow([teto, fmt(m), fmt(s), ano, fmt(o["b"]), fmt(o["b"] - 100 * b_tes[ano]), fmt(o["g"]),
                                fmt(o["pb"]), fmt(o["desp"]), fmt(o["dG"]), fmt(o["dGpib"])])
print("ok:", saida)
