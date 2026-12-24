# Investir mais faz a dívida cair?

Contas do vídeo de 22/12/2026 ([YouTube](https://youtu.be/A_HWw3VB4ao) · [Instagram](https://www.instagram.com/reel/DhQpO25A0eD/)) e do artigo do [Substack](https://henriquearake1.substack.com) sobre a Nota de Política Econômica nº 93 do Made/USP (Brenck, Klein e Stumm, 07/12/2026), que simulou um limite de gasto maior, com a folga toda em investimento público.

Esta pasta não faz parte da série "Isso prova fraude?". Ela está aqui porque é neste repositório que eu publico o código dos meus vídeos, e nada nela trata de fraude.

## O que o código mostra

| Conta | Resultado | Arquivo |
|---|---|---|
| A simulação do Made, refeita com os dados do Tesouro | A dívida de 2030 bate com a Tabela 1 da nota a até 0,07 ponto do PIB nos oito cenários | `replica_npe93.py` |
| A Selic que apaga a vantagem do teto de 4%, com multiplicador de 2,4 e sem contar a inflação | 0,21 ponto a mais de 2027 a 2030, partindo da minha réplica (−0,40), ou 0,25 ponto, partindo do número publicado (−0,48) | `juros_npe93.py` |
| A mesma regra mantida até 2036 | A dívida passa a do Tesouro em 2032 e termina 4,8 pontos acima (4,3 na conta de Victor Rangel) | `replica_2036.py` |
| A meta de resultado primário aplicada à proposta | Com o teto de 4%, a meta seria descumprida de 2028 a 2030. Com o investimento contido no piso da banda, ele cairia de R$ 336 bi para R$ 184 bi, e a dívida de 2030 ficaria 0,11 ponto acima da do Tesouro | `meta_primario.py` |

As contas usam a regra fiscal como a nota a descreveu. Elas não incluem a Emenda Constitucional nº 143, publicada em 13/12/2026, que limita a 1,8% ao ano o crescimento real da despesa enquanto a dívida bruta subir em proporção do PIB, nem o limite de 2% da Lei Complementar nº 239/2026. O artigo trata das duas.

São simulações sobre a simulação do Made, e não previsões. Elas herdam o multiplicador fixo e o cenário do Tesouro, que conta com receitas ainda não identificadas de 1,65% do PIB em 2030.

## Como rodar

É preciso ter Python 3 com `openpyxl` (e `matplotlib`, para as figuras). Dentro desta pasta:

```
pip install openpyxl matplotlib
python replica_npe93.py dados/rpf2026_1.csv
python juros_npe93.py dados/rpf2026_1.csv
python replica_2036.py dados/RPF-2026-1-anexo-estatistico.xlsx
python meta_primario.py
python graficos.py
```

`saida.txt` tem o que os quatro primeiros imprimem.

## Arquivos

| Arquivo | O que é |
|---|---|
| `extrai_rpf.py` | Lê o anexo do Tesouro e gera `dados/rpf2026_1.csv`, com a célula de origem de cada série |
| `replica_npe93.py` | Refaz a simulação da nota, de 2027 a 2030 |
| `juros_npe93.py` | Acrescenta a reação da Selic, pela sensibilidade da dívida que o Banco Central publica |
| `tabela_resultados.py`, `resultados_npe93.csv` | A grade inteira: teto, multiplicador, Selic e ano |
| `replica_2036.py` | Mantém a regra até 2036 |
| `meta_primario.py`, `resultados_meta.csv` | Aplica a meta de primário, a redução para 50% e o contingenciamento |
| `graficos.py`, `figuras/` | Os gráficos e as tabelas do artigo |

## Fontes e créditos

- Made/USP, [NPE 93](https://madeusp.com.br/publicacoes/artigos/alteracoes-nos-parametros-do-regime-fiscal-sustentavel-efeitos-do-aumento-do-investimento-publico-no-crescimento-e-na-divida-publica/), 07/12/2026: equações (p. 4 e 5) e Tabela 1 (p. 9).
- Tesouro Nacional, [Relatório de Projeções Fiscais, 1º semestre de 2026](https://www.tesourotransparente.gov.br/publicacoes/relatorio-de-projecoes-fiscais/2026/20): anexo estatístico, sem alteração, e Tabela 12 do relatório (p. 31).
- Banco Central, Estatísticas Fiscais, 30/11/2026, p. 3: 1 ponto de Selic por 12 meses equivale a R$ 66,0 bi, ou 0,49% do PIB, na dívida bruta.
- [LC 200/2023](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp200.htm), arts. 2º, 5º e 7º; [Lei de Responsabilidade Fiscal](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp101.htm), arts. 4º e 9º; [EC 143/2026](https://www.planalto.gov.br/ccivil_03/constituicao/emendas/emc/emc143.htm).
- Victor Rangel, [investimento-publico-juros-divida](https://github.com/vr-rodrigues/investimento-publico-juros-divida), dezembro de 2026, licença MIT. Ele refez a nota antes de mim e com mais precisão (erro máximo de 0,017 ponto). `meta_primario.py` roda também com as convenções dele, e `dados/rangel_trajetorias.csv` é um extrato dos resultados dele. A licença está em `dados/LICENSE-rangel.txt`.

Henrique Arake · doutor em análise econômica do direito
