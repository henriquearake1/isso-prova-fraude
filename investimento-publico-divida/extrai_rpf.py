# Extrai do Anexo Estatistico do RPF 2026/1 (Tesouro Nacional, jun/2026) as series
# do Cenario de Referencia usadas na NPE 93 do Made, 2025-2030, com a celula de origem.
# Uso: python -I extrai_rpf.py <anexo.xlsx> <saida.csv>
import sys, csv, openpyxl
xl, out = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(xl, data_only=True)
COLS = {2025: "C", 2026: "D", 2027: "E", 2028: "F", 2029: "G", 2030: "H"}
# (id, descricao, unidade, aba, linha, rotulo esperado na coluna A)
SERIES = [
 ("receita_liquida", "Receita liquida do Governo Central", "R$ bi correntes", "Tabela 1", 50, "3. RECEITA L"),
 ("receita_liquida_pib", "Receita liquida do Governo Central", "% do PIB", "Tabela 2", 50, "3. RECEITA L"),
 ("receitas_adicionais", "Receitas adicionais (nao identificadas) necessarias para as metas", "R$ bi correntes", "Tabela 1", 40, "1.5 - Receitas Adicionais"),
 ("receitas_adicionais_pib", "Receitas adicionais (nao identificadas) necessarias para as metas", "% do PIB", "Tabela 2", 40, "1.5 - Receitas Adicionais"),
 ("despesa_primaria_total", "Despesa primaria total do Governo Central", "R$ bi correntes", "Tabela 1", 51, "4. DESPESA PRIM"),
 ("despesa_primaria_total_pib", "Despesa primaria total do Governo Central", "% do PIB", "Tabela 2", 51, "4. DESPESA PRIM"),
 ("limite_de_gastos", "Limite de gastos (LC 200/2023)", "R$ bi correntes", "Tabela 1", 81, "LIMITE DE GASTOS"),
 ("despesa_sujeita_limite", "Despesas sujeitas ao limite", "R$ bi correntes", "Tabela 1", 82, "Despesas sujeitas ao Limite"),
 ("despesa_sujeita_limite_pib", "Despesas sujeitas ao limite", "% do PIB", "Tabela 2", 82, "Despesas sujeitas ao Limite"),
 ("primario_gc_rs", "Resultado primario do Governo Central", "R$ bi correntes", "Tabela 1", 64, "5. RESULTADO PRIM"),
 ("primario_gc_pib", "Resultado primario do Governo Central", "% do PIB", "Tabela 2", 64, "5. RESULTADO PRIM"),
 ("primario_spnf_pib", "Resultado primario do Setor Publico nao Financeiro", "% do PIB", "Tabela 2", 67, "8. RESULTADO PRIM"),
 ("juros_dbgg", "Juros nominais da DBGG", "R$ bi correntes", "Tabela 1", 69, "10. JUROS DA D"),
 ("juros_dbgg_pib", "Juros nominais da DBGG", "% do PIB", "Tabela 2", 69, "10. JUROS DA D"),
 ("dbgg", "Divida Bruta do Governo Geral (dez)", "R$ bi correntes", "Tabela 1", 72, "13. D"),
 ("dbgg_pib", "Divida Bruta do Governo Geral (dez)", "% do PIB", "Tabela 2", 72, "13. D"),
 ("taxa_implicita_dbgg", "Taxa implicita nominal da DBGG", "% a.a.", "Tabela 1", 86, "D"),
 ("pib_nominal", "PIB nominal", "R$ bi correntes", "Tabela 3", 9, "PIB (R$"),
 ("pib_cresc_real", "Crescimento real do PIB", "% a.a.", "Tabela 3", 8, "Crescimento real do PIB"),
 ("pib_cresc_nominal", "Crescimento nominal do PIB", "% a.a.", "Tabela 3", 7, "Crescimento nominal do PIB"),
 ("deflator_pib", "Deflator implicito do PIB", "% a.a.", "Tabela 3", 10, "Deflator do PIB"),
 ("ipca", "IPCA acumulado no ano", "% a.a.", "Tabela 3", 11, "IPCA acumulado"),
 ("selic_media", "Selic media", "% a.a.", "Tabela 3", 14, "Taxa Selic m"),
 ("selic_fim", "Selic fim de periodo", "% a.a.", "Tabela 3", 15, "Selic - final"),
 ("dbgg_pib_cenario_inicial", "DBGG no Cenario Inicial (sem receitas adicionais; com contingenciamento)", "% do PIB", "Tabela 5", 6, "D"),
]
rows = []
for sid, desc, un, aba, lin, rot in SERIES:
    ws = wb[aba]
    label = str(ws[f"A{lin}"].value)
    assert label.startswith(rot) or rot in label, (aba, lin, label)
    vals = [ws[f"{COLS[y]}{lin}"].value for y in COLS]
    rows.append([sid, desc, un, f"Anexo Estatistico / {aba}", f"C{lin}:H{lin}", label.strip()] + [round(v, 4) for v in vals] + [""])
# Variacao real da RLA: nao esta no anexo; vem da Tabela 12 do relatorio (p. 31, PDF p. 35)
rla = {2025: "", 2026: 6.4, 2027: 4.1, 2028: 7.6, 2029: 5.9, 2030: 5.4}
rows.append(["var_real_rla_t1", "Variacao real da Receita Liquida Ajustada usada no limite do ano (t-1)", "% a.a.",
             "Relatorio (PDF) / Tabela 12 - Crescimento do limite de despesa - cenario de referencia", "p. 31 (PDF p. 35)",
             "Variacao real da receita liquida ajustada (t-1)"] + [rla[y] for y in COLS] +
            ["Nao consta do anexo em Excel; transcrita do PDF. 2025 nao consta da tabela."])
lim = {2025: "", 2026: 2.5, 2027: 2.5, 2028: 2.5, 2029: 2.5, 2030: 2.5}
rows.append(["cresc_real_limite", "Crescimento real do limite de despesa (70% da RLA, entre 0,6% e 2,5%)", "% a.a.",
             "Relatorio (PDF) / Tabela 12", "p. 31 (PDF p. 35)", "Crescimento real do limite de despesa considerando parametros minimo e maximo"] + [lim[y] for y in COLS] + ["70% x RLA daria 4,5; 2,9; 5,3; 4,2; 3,8 (2026-2030): o teto de 2,5% e que limita."])
# Derivadas (calculo proprio, nao do Tesouro)
def get(sid): return next(r for r in rows if r[0] == sid)
i = get("taxa_implicita_dbgg"); d = get("deflator_pib")
real = [round(((1 + i[6+k]/100) / (1 + d[6+k]/100) - 1) * 100, 4) for k in range(6)]
rows.append(["taxa_implicita_real_dbgg", "Taxa implicita real da DBGG = (1+taxa implicita)/(1+deflator)-1", "% a.a.",
             "CALCULO PROPRIO", "Tabela 1 C86:H86 e Tabela 3 C10:H10", "derivada"] + real + ["Nao publicada pelo Tesouro; deflacionada pelo deflator do PIB, como na NPE 93."])
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["id", "descricao", "unidade", "arquivo_aba", "celulas_2025_a_2030", "rotulo_na_fonte"] + [str(y) for y in COLS] + ["nota"])
    for r in rows:
        w.writerow([str(x).replace(".", ",") if isinstance(x, float) else x for x in r])
print(len(rows), "series gravadas em", out)
