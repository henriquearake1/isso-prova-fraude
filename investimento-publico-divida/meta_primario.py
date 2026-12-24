"""O que a meta de resultado primário e a LC 200/2023 fariam com a proposta simulada na NPE 93 do Made.

Uso: python meta_primario.py [dados/RPF-2026-1-anexo-estatistico.xlsx]      (requer openpyxl)

Três contas, de 2027 a 2030, com a despesa extra toda em investimento:
  1. "nota":    a simulação do Made (90% da receita; teto de 3% ou 4%), sem consequência para o descumprimento da meta;
  2. "50%":     se a meta de um ano é descumprida, o limite de dois anos depois cresce até 50% da receita
                (LC 200/2023, art. 5º, II; a nota não diz se a proposta mudaria esse percentual);
  3. "contida": o investimento extra de cada ano é contingenciado até o primário voltar ao piso da banda da meta
                (LRF, art. 9º; LC 200/2023, art. 2º, § 3º). O contingenciamento não reduz a base do limite seguinte.

O centro da meta é o primário do Cenário de Referência do Tesouro, que o atinge por construção, já descontadas as
exceções (RPF 2026/1, p. 7, 31 e 35, Gráfico 18). O piso da banda fica 0,25 ponto do PIB abaixo (LRF, art. 4º, § 5º, IV).

Cada conta roda em duas convenções, porque a nota não informa todas:
  "arake":  a da minha réplica (replica_npe93.py): deflator do PIB para tudo e taxa implícita publicada no anexo;
  "rangel": a de R/npe_model.R, de Victor Rangel (github.com/vr-rodrigues/investimento-publico-juros-divida, licença MIT,
            Copyright (c) 2026 Victor Rangel): deflatores arredondados, IPCA na despesa e na receita, juros do ano sobre a
            dívida do ano anterior e receita extra no cálculo do limite. Reproduz a nota com erro máximo de 0,017 ponto.

No fim, o programa ilustra a falta de limite do modelo, apontada por Samuel Pessôa: multiplica o investimento extra por 2 e por 5.

É uma simulação sobre outra simulação, e não uma previsão: herda o multiplicador fixo, os juros e a inflação parados e as
receitas não identificadas do cenário do Tesouro.
Não inclui o limite de 1,8% da Emenda Constitucional nº 143/2026, publicada depois da nota.
"""
import csv
import os
import sys

import openpyxl

AQUI = os.path.dirname(os.path.abspath(__file__))
ANEXO = os.path.join(AQUI, "dados", "RPF-2026-1-anexo-estatistico.xlsx")
ANOS = range(2025, 2031)
# Variação real da receita líquida ajustada usada no limite de cada ano (RPF 2026/1, Tabela 12, p. 31; não está no anexo)
RLA = {2027: 4.1, 2028: 7.6, 2029: 5.9, 2030: 5.4}
BANDA = 0.0025


def le_anexo(caminho):
    wb = openpyxl.load_workbook(caminho, data_only=True)

    def linha(aba, rotulo):
        achadas = []
        for r in wb[aba].iter_rows(values_only=True):
            c = [x for x in r if x is not None]
            if c and str(c[0]).strip().startswith(rotulo):
                achadas.append(dict(zip(range(2024, 2037), [x for x in c[1:] if isinstance(x, (int, float))])))
        assert len(achadas) == 1, (aba, rotulo, len(achadas))
        return achadas[0]

    return dict(
        pib=linha("Tabela 3", "PIB (R$"), deflator=linha("Tabela 3", "Deflator do PIB"), ipca=linha("Tabela 3", "IPCA"),
        receita=linha("Tabela 1", "3. RECEITA"), primario=linha("Tabela 2", "5. RESULTADO"),
        divida=linha("Tabela 2", "13. D"), divida_rs=linha("Tabela 1", "13. D"), juros=linha("Tabela 1", "10. JUROS"),
        taxa=linha("Tabela 1", "Dívida bruta do governo geral (% a.a.)"), limite=linha("Tabela 1", "LIMITE DE GASTOS"),
        sujeita=linha("Tabela 1", "Despesas sujeitas ao Limite"))


def prepara(d, conv):
    arred = (lambda x: round(x, 1)) if conv == "rangel" else (lambda x: x)
    P, Pi = {2025: 1.0}, {2025: 1.0}
    for a in ANOS[1:]:
        P[a] = P[a - 1] * (1 + arred(d["deflator"][a]) / 100)
        Pi[a] = Pi[a - 1] * (1 + arred(d["ipca"][a]) / 100)
    if conv == "arake":
        Pi = P
    r = {}
    for a in ANOS[1:]:
        i = d["juros"][a] / d["divida_rs"][a - 1] if conv == "rangel" else d["taxa"][a] / 100
        r[a] = (1 + i) / (1 + arred(d["deflator"][a]) / 100) - 1
    return dict(Y={a: d["pib"][a] / P[a] for a in ANOS}, T={a: d["receita"][a] / Pi[a] for a in ANOS},
                p={a: d["primario"][a] / 100 for a in ANOS}, b={a: d["divida"][a] / 100 for a in ANOS}, r=r,
                S=d["sujeita" if conv == "rangel" else "limite"][2026] / Pi[2026], conv=conv)


def simula(B, teto, m, regra="nota", escala=1.0, eps=1.0, lam=0.7):
    """regra: 'nota', '50%' ou 'contida'; escala multiplica o investimento extra. Devolve, por ano, a dívida, a diferença
    para o Tesouro, o primário etc."""
    Y, T, p, b0, r = B["Y"], B["T"], B["p"], B["b"], B["r"]
    base = lim = B["S"]
    b, ant = b0[2026], Y[2026]
    dT_ant, cumpriu, saida = {2025: 0.0, 2026: 0.0}, {}, {}
    for a in RLA:
        rla = RLA[a] / 100
        if B["conv"] == "rangel" and a > 2027:   # a receita extra do ano anterior também aumenta o limite
            rla += (T[a - 1] + dT_ant[a - 1]) / (T[a - 2] + dT_ant[a - 2]) - T[a - 1] / T[a - 2]
        proporcao = 0.5 if regra == "50%" and cumpriu.get(a - 2) is False else 0.9
        cresce = min(max(proporcao * rla, 0.006), teto / 100)
        base *= 1 + min(max(0.7 * RLA[a] / 100, 0.006), 0.025)
        lim *= 1 + cresce
        extra = escala * (lim - base)

        def primario(x):
            dY = m * x
            return (p[a] * Y[a] - x + lam * eps * T[a] * dY / Y[a]) / (Y[a] + dY)

        piso = p[a] - BANDA
        if regra == "contida" and primario(extra) < piso:
            lo, hi = 0.0, extra
            for _ in range(80):
                meio = (lo + hi) / 2
                lo, hi = (lo, meio) if primario(meio) < piso else (meio, hi)
            extra = lo
        y = Y[a] + m * extra
        dT_ant[a] = eps * T[a] * m * extra / Y[a]
        s = primario(extra)
        gap = b0[a] - (b0[a - 1] * (1 + r[a]) / (Y[a] / Y[a - 1]) - p[a])
        b = b * (1 + r[a]) / (y / ant) - s + gap
        ant = y
        cumpriu[a] = s >= piso - 1e-9
        saida[a] = dict(divida=100 * b, dif=100 * (b - b0[a]), primario=100 * s, dif_primario=100 * (s - p[a]),
                        extra=extra, extra_pib=100 * extra / Y[a], limite=100 * cresce, cumpriu=cumpriu[a])
    return saida


if __name__ == "__main__":
    dados = le_anexo(sys.argv[1] if len(sys.argv) > 1 else ANEXO)
    linhas = []
    for conv in ("rangel", "arake"):
        B = prepara(dados, conv)
        print(f"\n=== Convenção '{conv}' ===")
        for teto in (3, 4):
            for m in (2.4, 2.0, 1.0):
                for regra in ("nota", "50%", "contida"):
                    o = simula(B, teto, m, regra)
                    total = sum(v["extra"] for v in o.values())
                    print(f"teto {teto}% m={m} {regra:8s} extra 2027-30: R$ {total:5.1f} bi | "
                          + " ".join(f"{a}: dív {v['dif']:+.2f} prim {v['dif_primario']:+.2f}{'' if v['cumpriu'] else '*'}"
                                     for a, v in o.items()))
                    for a, v in o.items():
                        linhas.append([conv, teto, m, regra, a] + [round(v[k], 4) for k in
                                      ("divida", "dif", "primario", "dif_primario", "extra", "extra_pib", "limite")] + [int(v["cumpriu"])])
        print("o 'terceiro cenário' de Samuel Pessôa (teto de 4%, m=2.4, investimento extra multiplicado, em 2030):")
        for e in (1, 2, 5):
            v = simula(B, 4, 2.4, escala=e)[2030]
            print(f"   x{e}: dívida {v['dif']:+.2f} contra o Tesouro; primário de {v['primario']:+.2f}% do PIB")
    print("\n(*) primário abaixo do piso da banda: meta descumprida. 'dív' e 'prim': diferença para o Tesouro, em pontos do PIB.")
    with open(os.path.join(AQUI, "resultados_meta.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["convencao", "teto_pct", "multiplicador", "regra", "ano", "divida_pib", "dif_divida_vs_tesouro_pp", "primario_pib",
                    "dif_primario_vs_centro_pp", "investimento_extra_rs_bi_2025", "investimento_extra_pib", "cresc_real_limite", "meta_cumprida"])
        w.writerows(linhas)
