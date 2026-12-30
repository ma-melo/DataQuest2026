"""Refaz os testes do pôster com os dados salvos nos notebooks e grava resultados.json.

Uso, na raiz do repositório: python posters/familia/conferir.py
Precisa de numpy, pandas, scipy e lifelines (já estão em requirements.txt).

[NOVO] marca o que não está nos notebooks e foi calculado para este pôster.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from lifelines import CoxPHFitter, CoxTimeVaryingFitter, KaplanMeierFitter
from lifelines.statistics import multivariate_logrank_test, proportional_hazard_test
from lifelines.utils import to_episodic_format
from scipy import stats
from scipy.cluster.vq import kmeans2

AQUI = Path(__file__).absolute().parent
sys.path.insert(0, str(AQUI.parent))
import dados as d

BRASIL = 76
MEDIDAS = dict(tfr='TFR', lex='LEx', imr='IMR', idade='MedianAgePop')
X = ['tfr', 'lex']
grupo = {r['LocID']: r['nome'] for r in d.initial}
df = pd.DataFrame([dict(id=i, nome=d.first[i]['Location'], grupo=grupo[i], ano=d.crossed.get(i, np.nan),
                        **{k: d.first[i][v] for k, v in MEDIDAS.items()}) for i in sorted(d.ids)]).set_index('id')
inicio = df.groupby('grupo')[X].median()
ja_abaixo = sorted(df[df.ano == 1950].nome)
df = df[df.ano != 1950]
df['tempo'] = df.ano.fillna(2100) - 1950
df['evento'] = df.ano.notna().astype(int)
z = (df[list(MEDIDAS)] - df[list(MEDIDAS)].mean()) / df[list(MEDIDAS)].std()
r = dict(ja_abaixo_em_1950=ja_abaixo)


def cox(q):
    m = CoxPHFitter().fit(q[['tempo', 'evento']].join(z[X]), 'tempo', 'evento')
    return m, {k: dict(hr=float(np.exp(m.params_[k])), p=float(m.summary.p[k]),
                       ic=[float(v) for v in np.exp(m.confidence_intervals_.loc[k])]) for k in X}


# H1 · Wilcoxon pareado. O notebook 03 compara 1950 e 2024; aqui é 2023, último ano estimado. [NOVO]
a, b = (np.array([s[i]['TFR'] for i in sorted(d.ids)]) for s in (d.first, d.last))
w = stats.wilcoxon(b, a)
r['h1'] = dict(W=float(w.statistic), p=float(w.pvalue), caiu=int((b < a).sum()), subiu=int((b > a).sum()),
               mediana_1950=float(np.median(a)), mediana_2023=float(np.median(b)),
               subiram=sorted(d.first[i]['Location'] for i in d.ids if d.last[i]['TFR'] > d.first[i]['TFR']))

# H2 · Kaplan-Meier e log-rank (notebook 05)
lr = multivariate_logrank_test(df.tempo, df.grupo, df.evento)
r['h2'] = dict(qui2=float(lr.test_statistic), p=float(lr.p_value), n=len(df), chegadas=int(df.evento.sum()),
               projetadas=int((df.ano > 2023).sum()), grupos={})
for g, s in df.groupby('grupo'):
    m = 1950 + int(KaplanMeierFitter().fit(s.tempo, s.evento).median_survival_time_)
    assert (s.ano <= m).sum() * 2 >= len(s) > (s.ano < m).sum() * 2      # "metade até m" vale na contagem simples
    r['h2']['grupos'][g] = dict(n=len(s), metade_ate=m, tfr=float(inicio.tfr[g]), lex=float(inicio.lex[g]),
                                nao_chegam=int(s.ano.isna().sum()))
# O mesmo teste só com anos observados, censurando em 2023 [NOVO]
o = df.assign(evento=(df.ano <= 2023).astype(int), tempo=np.where(df.ano <= 2023, df.tempo, 73))
lo = multivariate_logrank_test(o.tempo, o.grupo, o.evento)
r['h2_so_observado'] = dict(qui2=float(lo.test_statistic), p=float(lo.p_value), chegadas=int(o.evento.sum()))

# E se os grupos usassem só 1950? O k-means do notebook 04 junta sete anos de referência. [NOVO]
ajustes = [kmeans2(z.values, 3, minit='++', seed=s, iter=100) for s in range(50)]
centros, rotulo = min(ajustes, key=lambda q: ((z.values - q[0][q[1]]) ** 2).sum())
r['h2_outros_grupos'] = {}
for nome, g in [('k-means só com 1950', pd.Series(rotulo, df.index).map(df.tfr.groupby(rotulo).mean().rank())),
                ('terços da fecundidade de 1950', pd.qcut(df.tfr, 3, labels=False))]:
    metades = [1950 + int(KaplanMeierFitter().fit(s.tempo, s.evento).median_survival_time_) for _, s in df.groupby(g)]
    r['h2_outros_grupos'][nome] = dict(metade_ate=metades, p=float(multivariate_logrank_test(df.tempo, g, df.evento).p_value))

# H3 · Cox (notebook 05), com o teste de riscos proporcionais
m, r['h3'] = cox(df)
r['h3_dp'] = {k: float(df[k].std()) for k in X}
ph = proportional_hazard_test(m, df[['tempo', 'evento']].join(z[X]), time_transform='rank').summary.p
r['h3_schoenfeld_p'] = {k: float(v) for k, v in ph.items()}
r['h3_so_observado'] = cox(o)[1]                                         # [NOVO]
# "Pode encolher": efeito da fecundidade com o tempo. O notebook 05 (célula 18) multiplica pelo log da duração
# final de cada país, o que põe o resultado dentro da variável. O certo é um registro por país e ano. [NOVO]
e = to_episodic_format(df[['tempo', 'evento']].join(z[X]).reset_index(), duration_col='tempo', event_col='evento', id_col='id')
e['tfr_log'] = e.tfr * np.log(e['stop'])
tv = CoxTimeVaryingFitter().fit(e, id_col='id', event_col='evento', start_col='start', stop_col='stop').params_
r['h3_tfr_no_tempo'] = {1950 + t: round(float(np.exp(tv['tfr'] + tv['tfr_log'] * np.log(t))), 3) for t in (10, 30, 60, 100, 150)}
assert tv['tfr'] < 0 < tv['tfr_log']                                      # atrasa, e cada vez menos

# Brasil · os 20 países mais parecidos em 1950, nas quatro medidas do agrupamento [NOVO]
dist = lambda cols: np.sqrt(((z[cols] - z.loc[BRASIL, cols]) ** 2).sum(axis=1)).drop(BRASIL).sort_values()
viz = df.loc[dist(list(MEDIDAS)).index[:20]].sort_values('ano')
r['brasil'] = dict(ano=int(df.ano[BRASIL]), antes_no_grupo=int((df[df.grupo == grupo[BRASIL]].ano < df.ano[BRASIL]).sum()),
                   vizinhos=[dict(id=int(i), nome=v.nome, ano=None if np.isnan(v.ano) else int(v.ano)) for i, v in viz.iterrows()])
# Sensibilidade: quantos chegaram antes do Brasil ao mudar o número de vizinhos e de medidas
r['brasil']['sensibilidade'] = [dict(medidas=len(c), vizinhos=k, antes=int((df.ano[dist(c).index[:k]] < df.ano[BRASIL]).sum()))
                                for c in (X, list(MEDIDAS)) for k in (10, 15, 20, 25, 30, 40)]

assert round(r['h2']['qui2'], 1) == 229.0 and [round(r['h3'][k]['hr'], 3) for k in X] == [.508, 1.778], 'difere do notebook 05'
(AQUI / 'resultados.json').write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding='utf-8')
if __name__ == '__main__':
    print(json.dumps(r, indent=1, ensure_ascii=False))
