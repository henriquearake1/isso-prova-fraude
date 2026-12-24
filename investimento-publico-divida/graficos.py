"""Gráficos e tabelas (PNG) do artigo do Substack.

Uso: python graficos.py [pasta de saída]      (requer matplotlib e openpyxl)

Os números vêm de meta_primario.py, replica_npe93.py e dados/rangel_trajetorias.csv, que é um extrato de
outputs/cenarios_trajetorias.csv do repositório de Victor Rangel (github.com/vr-rodrigues/investimento-publico-juros-divida,
licença MIT). Os números publicados na NPE 93 estão digitados abaixo, com a página.
"""
import csv
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

import meta_primario as mp

SAIDA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(mp.AQUI, "figuras")
os.makedirs(SAIDA, exist_ok=True)
fontes = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams.update({"font.family": "Inter" if "Inter" in fontes else "DejaVu Sans", "font.size": 12,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False})
AZUL, LARANJA, VERDE = "#257de0", "#f47230", "#00b894"
TINTA, CINZA, GRADE = "#191919", "#666666", "#e6e6e6"
LARG, DPI = 9.1, 160   # 1456 px


def br(x, casas=2, sinal=False):
    s = f"{x:+.{casas}f}" if sinal else f"{x:.{casas}f}"
    return s.replace(".", ",").replace("-", "−")


def titulo(fig, t, sub, y=0.965):
    fig.text(0.035, y, t, fontsize=16, fontweight="bold", color=TINTA, va="top")
    fig.text(0.035, y - 0.062, sub, fontsize=11.5, color=CINZA, va="top", linespacing=1.4)


# ---------------------------------------------------------------- Gráfico 1: dívida até 2036
traj = {}
with open(os.path.join(mp.AQUI, "dados", "rangel_trajetorias.csv"), encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["teto"] == "0.04":
            traj.setdefault(r["cenario"], {})[int(r["ano"])] = float(r["dif_vs_tesouro_pp"])

fig, ax = plt.subplots(figsize=(LARG, 5.9), dpi=DPI)
fig.subplots_adjust(left=0.075, right=0.70, top=0.785, bottom=0.09)
titulo(fig, "Mantida a regra depois de 2030, a dívida passa a do Tesouro",
       "Dívida bruta com o teto de 4%: diferença para a projeção do Tesouro, em pontos do PIB.\nOs anos marcados são os primeiros em que a dívida fica acima da projeção.")
ax.axvspan(2030.5, 2036.35, color="#f5f5f3", zorder=0)
ax.text(2030.62, 8.75, "fora do horizonte da nota do Made", fontsize=10.5, color=CINZA, va="center")
ax.axhline(0, color=TINTA, lw=1.1, zorder=2)
series = [("G", VERDE, "Modelo completo do Rangel\n(multiplicador de 0,6)"),
          ("A", AZUL, "Conta do Made\n(multiplicador de 2,4)"),
          ("B", LARANJA, "Conta do Made com juros e\ninflação reagindo (2,4)")]
for k, cor, nome in series:
    xs = sorted(traj[k]); ys = [traj[k][x] for x in xs]
    ax.plot(xs, ys, color=cor, lw=2.4, zorder=3, solid_capstyle="round")
    ax.plot(xs[-1], ys[-1], "o", ms=8, color=cor, mec="white", mew=1.6, zorder=4)
    ax.text(2036.55, ys[-1], f"{br(ys[-1], 1, True)}", fontsize=13, fontweight="bold", color=TINTA, va="center", clip_on=False)
    ax.text(2037.45, ys[-1], nome, fontsize=10.8, color=TINTA, va="center", clip_on=False, linespacing=1.3)
for ano, k, cor, dx, dy in ((2032, "A", AZUL, -0.32, 0.62), (2035, "B", LARANJA, 0.38, -0.95)):
    ax.plot(ano, traj[k][ano], "o", ms=8, color=cor, mec="white", mew=1.6, zorder=4)
    ax.text(ano + dx, traj[k][ano] + dy, str(ano), fontsize=11, fontweight="bold", color=TINTA, ha="center", va="center")
ax.text(2036.55, 0, "0", fontsize=13, fontweight="bold", color=TINTA, va="center", clip_on=False)
ax.text(2037.45, 0, "Projeção do Tesouro", fontsize=10.8, color=TINTA, va="center", clip_on=False)
ax.set_xlim(2026, 2036.35); ax.set_ylim(-2.1, 9.3)
ax.set_xticks(range(2026, 2037, 2)); ax.set_yticks(range(-2, 9, 2)); ax.set_yticklabels([br(v, 0, v != 0) for v in range(-2, 9, 2)])
ax.grid(axis="y", color=GRADE, lw=0.8); ax.set_axisbelow(True); ax.tick_params(length=0, colors=CINZA, labelsize=11)
ax.spines["bottom"].set_visible(False)
fig.savefig(os.path.join(SAIDA, "grafico-1-divida-ate-2036.png")); plt.close(fig)

# ---------------------------------------------------------------- Gráfico 2: primário contra a banda da meta
dados = mp.le_anexo(mp.ANEXO)
R, H = mp.prepara(dados, "rangel"), mp.prepara(dados, "arake")
fig, ax = plt.subplots(figsize=(LARG, 5.2), dpi=DPI)
fig.subplots_adjust(left=0.085, right=0.80, top=0.775, bottom=0.12)
titulo(fig, "Com o teto de 4%, a meta de primário seria descumprida desde 2028",
       "Resultado primário simulado, com multiplicador de 2,4: distância do centro da meta, em pontos do PIB", y=0.96)
ax.axhspan(-0.25, 0, color="#dfeee4", zorder=0)
ax.axhline(0, color=TINTA, lw=1.1, zorder=2); ax.axhline(-0.25, color="#3f7d57", lw=1.2, ls=(0, (5, 3)), zorder=2)
ax.text(2026.72, 0.018, "centro da meta (cenário do Tesouro)", fontsize=10.5, color=CINZA, va="bottom")
ax.text(2030.08, -0.268, "piso da banda: meta descumprida abaixo daqui", fontsize=10.5, color=CINZA, va="top", ha="right")
for teto, cor in ((3, LARANJA), (4, AZUL)):
    o = mp.simula(R, teto, 2.4)
    xs = list(o); ys = [o[a]["dif_primario"] for a in xs]
    ax.plot(xs, ys, color=cor, lw=2.4, marker="o", ms=8, mec="white", mew=1.6, zorder=3)
    for a, y in zip(xs, ys):
        if teto == 4 or a == 2030:
            ax.annotate(br(y, 2, True), (a, y), (0, -17 if teto == 4 else 16), textcoords="offset points", ha="center", va="center", fontsize=11, color=TINTA)
    ax.text(2030.14, ys[-1], f"Teto de {teto}%", fontsize=12, fontweight="bold", color=TINTA, va="center", clip_on=False)
ax.set_xlim(2026.7, 2030.1); ax.set_ylim(-0.80, 0.09); ax.set_xticks(range(2027, 2031))
t = [0, -0.2, -0.4, -0.6, -0.8]; ax.set_yticks(t); ax.set_yticklabels([br(v, 1) if v else "0" for v in t])
ax.grid(axis="y", color=GRADE, lw=0.8); ax.set_axisbelow(True); ax.tick_params(length=0, colors=CINZA, labelsize=11)
ax.spines["bottom"].set_visible(False)
fig.savefig(os.path.join(SAIDA, "grafico-2-primario-e-meta.png")); plt.close(fig)


# ---------------------------------------------------------------- Tabelas
def tabela(arq, tit, sub, cab, linhas, larguras, destaque=(), alt_linha=0.40, alt_cab=0.62, esq=1, topo=0.98):
    alt = topo + alt_cab + alt_linha * len(linhas) + 0.12
    fig = plt.figure(figsize=(LARG, alt), dpi=DPI)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(alt, 0); ax.axis("off")
    ax.text(0.03, 0.26, tit, fontsize=15, fontweight="bold", color=TINTA, va="center")
    ax.text(0.03, 0.60, sub, fontsize=11, color=CINZA, va="center")
    soma = sum(larguras); x = [0.03]
    for l in larguras:
        x.append(x[-1] + 0.94 * l / soma)
    y0 = topo
    for j, c in enumerate(cab):
        ax.text(x[j] if j < esq else x[j + 1] - 0.012, y0 + alt_cab / 2, c, fontsize=10.3, color=CINZA, va="center",
                ha="left" if j < esq else "right", linespacing=1.25)
    ax.plot([0.03, 0.97], [y0 + alt_cab] * 2, color=TINTA, lw=1)
    for i, lin in enumerate(linhas):
        y = y0 + alt_cab + alt_linha * (i + 0.5)
        if i in destaque:
            ax.axhspan(y - alt_linha / 2, y + alt_linha / 2, 0.02, 0.98, color="#eef4fb", zorder=0)
        for j, v in enumerate(lin):
            ax.text(x[j] if j < esq else x[j + 1] - 0.012, y, v, fontsize=11.3, color=TINTA, va="center",
                    ha="left" if j < esq else "right", fontweight="bold" if i in destaque else "normal", linespacing=1.2)
        ax.plot([0.03, 0.97], [y + alt_linha / 2] * 2, color=GRADE, lw=0.8)
    fig.savefig(os.path.join(SAIDA, arq)); plt.close(fig)


# NPE 93, Tabela 1, p. 9: cenário, teto, multiplicador, dívida/PIB e diferença publicada, primário/PIB
NOTA = [("1", 3, 2.4, 87.30, -0.15, 1.03), ("2", 4, 2.4, 86.97, -0.48, 0.61), ("5", 3, 2.0, 87.47, 0.02, 1.01),
        ("8", 4, 2.0, 87.44, -0.01, 0.56), ("4", 3, 1.5, 87.68, 0.23, 0.99), ("7", 4, 1.5, 88.03, 0.59, 0.49),
        ("3", 3, 1.0, 87.89, 0.44, 0.97), ("6", 4, 1.0, 88.63, 1.19, 0.41)]
lin = [["Tesouro", "2,5%", "", "87,44", "", "", "", "1,26"]]
for c, t, m, d, dif, p in NOTA:
    lin.append([f"Cenário {c}", f"{t}%", br(m, 1), br(d), br(mp.simula(R, t, m)[2030]["divida"]), br(mp.simula(H, t, m)[2030]["divida"]),
                br(dif, 2, True), br(p)])
tabela("tabela-1-cenarios-do-made.png", "Tabela 1. A simulação do Made, publicada e refeita", "Resultados em 2030, em % do PIB; diferença em pontos do PIB",
       ["", "Teto do\ngasto", "Multipli-\ncador", "Dívida na\nnota", "Réplica com as\nconvenções do\nRangel", "Minha\nréplica", "Diferença para\no Tesouro\n(nota)", "Primário\n(nota)"],
       lin, [1.35, .8, .95, 1, 1.45, .9, 1.4, .95], destaque=(1, 2), alt_cab=0.78)

T2 = [["Conta do Made mantida até 2036 (multiplicador de 2,4)", -0.48, 4.27, "2032"],
      ["A mesma conta, com juros e inflação reagindo", -1.18, 1.46, "2035"],
      ["Idem, com metade da inflação extra no deflator do PIB", 0.21, 9.16, "2030"],
      ["Idem, sem inflação extra no deflator do PIB", 1.64, 17.66, "2028"],
      ["Modelo completo (multiplicador de 0,6)", 1.19, 8.44, "2027"]]
tabela("tabela-2-modelo-do-rangel.png", "Tabela 2. O que muda quando as hipóteses mudam",
       "Teto de 4%: diferença da dívida bruta para a projeção do Tesouro, em pontos do PIB",
       ["", "2030", "2036", "Primeiro ano acima\ndo Tesouro"], [[a, br(b, 2, True), br(c, 1, True), d] for a, b, c, d in T2],
       [4.6, .8, .8, 1.6], alt_cab=0.56)

lin = []
for nome, regra in (("Como na nota do Made", "nota"), ("Com a redução para 50% depois do\ndescumprimento (LC 200, art. 5º, II)", "50%"),
                    ("Com o investimento contido no piso\nda banda (LRF, art. 9º)", "contida")):
    a, b = mp.simula(R, 4, 2.4, regra), mp.simula(H, 4, 2.4, regra)
    fora = [str(k) for k, v in a.items() if not v["cumpriu"]]
    lin.append([nome, f"{br(sum(v['extra'] for v in a.values()), 0)} ({br(sum(v['extra'] for v in b.values()), 0)})",
                f"{br(a[2030]['dif'], 2, True)} ({br(b[2030]['dif'], 2, True)})", "2028 a 2030" if len(fora) == 3 else "nenhum"])
tabela("tabela-3-a-meta-aplicada.png", "Tabela 3. A proposta com a meta de primário aplicada",
       "Teto de 4% e multiplicador de 2,4, com as convenções do Rangel; entre parênteses, a minha réplica",
       ["", "Investimento extra,\n2027 a 2030\n(R$ bi de 2025)", "Dívida de 2030:\ndiferença para o\nTesouro (pontos)", "Anos com a meta\ndescumprida"],
       lin, [3.6, 1.7, 1.9, 1.6], alt_linha=0.62, alt_cab=0.80)
print("figuras em", SAIDA)
