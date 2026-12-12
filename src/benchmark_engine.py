"""Moteur du benchmarking : maturité, écarts, bonnes pratiques, priorisation, robustesse.
Les évaluations de couverture viennent du corpus existant (non modifié). Les notes d'impact, de
transposabilité et de faisabilité viennent de data/benchmark_scoring.csv (à valider par l'auteur)."""
import numpy as np
import pandas as pd
from src.comparative_analysis import COUNTRIES, load, assessments

FOREIGN = COUNTRIES[1:]
DIM_WEIGHTS = {'D1': 15, 'D2': 12, 'D3': 12, 'D4': 15, 'D5': 10, 'D6': 12, 'D7': 12, 'D8': 12}
CRITERIA = {'G': 'Importance de l’écart', 'I': 'Impact attendu', 'T': 'Transposabilité', 'F': 'Faisabilité', 'E': 'Efficience'}
BASE_WEIGHTS = {'G': 30, 'I': 25, 'T': 20, 'F': 15, 'E': 10}
SCENARIOS = {
    'Référence': BASE_WEIGHTS,
    'Pondération égale': {'G': 20, 'I': 20, 'T': 20, 'F': 20, 'E': 20},
    'Priorité aux écarts': {'G': 45, 'I': 20, 'T': 15, 'F': 10, 'E': 10},
    'Priorité à l’impact': {'G': 20, 'I': 40, 'T': 15, 'F': 15, 'E': 10},
    'Priorité à la transposabilité': {'G': 20, 'I': 20, 'T': 35, 'F': 15, 'E': 10},
    'Priorité à la faisabilité': {'G': 20, 'I': 20, 'T': 15, 'F': 35, 'E': 10},
}
LEGAL_PROXIMITY = {'France': 80, 'Égypte': 75, 'Nigéria': 55}
HORIZONS = ['Court terme (0–12 mois)', 'Moyen terme (12–24 mois)', 'Long terme (24–36 mois)']
LEVELS = [(90, 'Complet'), (70, 'Avancé'), (45, 'Intermédiaire'), (20, 'Partiel'), (-1, 'Embryonnaire')]


def level(score):
    if pd.isna(score):
        return 'Non évalué'
    return next(label for floor, label in LEVELS if score >= floor)


def horizon(f):
    return HORIZONS[0] if f >= 70 else HORIZONS[1] if f >= 50 else HORIZONS[2]


def short_dimension_names(a):
    return a.drop_duplicates('Dimension_ID').set_index('Dimension_ID').Dimension.to_dict()


def criteria_matrix(a):
    """Critère × pays ; valeurs 0 / 0,5 / 1 ou 'ND' / 'NA'."""
    m = a.pivot(index=['Dimension_ID', 'Criterion_ID', 'Criterion'], columns='Country', values='Coverage')
    return m.reindex(columns=COUNTRIES)


def common_matrix(a):
    m = criteria_matrix(a).apply(pd.to_numeric, errors='coerce')
    return m.loc[m.isin([0,.5,1]).all(axis=1)]


def dimension_scores(a):
    """Identical perimeter across countries; ND/NA remain outside measured coverage."""
    return (common_matrix(a).groupby(level=0).mean()*100).reindex(columns=COUNTRIES,index=sorted(DIM_WEIGHTS))


def maturity_index(d):
    w = pd.Series(DIM_WEIGHTS, dtype=float)
    out = {}
    for c in d.columns:
        s = d[c].dropna()
        out[c] = float((s * w[s.index]).sum() / w[s.index].sum()) if len(s) else np.nan
    return pd.Series(out)


def dimension_gaps(d):
    """Écart du Maroc à la meilleure pratique, par dimension (points)."""
    best = d[FOREIGN].max(axis=1)
    leaders = d[FOREIGN].apply(lambda r: ' / '.join(r.index[(r == r.max()) & r.notna()]), axis=1)
    return pd.DataFrame({'Maroc': d['Maroc'], 'Meilleure pratique': best, 'Pays de référence': leaders,
                         'Écart': (best - d['Maroc']).clip(lower=0)})


def criterion_gaps(a):
    m = criteria_matrix(a)
    num = m.apply(pd.to_numeric, errors='coerce')
    best = num[FOREIGN].max(axis=1)
    ref = num[FOREIGN].apply(lambda r: ' / '.join(r.index[(r == r.max()) & r.notna()]) if r.notna().any() else '', axis=1)
    mar = num['Maroc']
    gap = ((best - mar) * 100).where(mar.notna(), 50.0).clip(lower=0).where(best.notna())
    out = pd.DataFrame({'Maroc': m['Maroc'], 'Meilleure pratique': best * 100, 'Pays de référence': ref, 'Écart': gap,
                        'Non évalué': mar.isna(), 'Convention 50': mar.isna() & best.notna(), 'Comparable': num.notna().all(axis=1)}).reset_index()
    return out


def recommendations():
    return load('benchmark_scoring')


def scoring(a, weights=None):
    """Tableau de priorisation : G, I, T, F, E, score, rang, horizon."""
    r = recommendations().copy()
    dg = dimension_gaps(dimension_scores(a))['Écart']
    cg = criterion_gaps(a).set_index('Criterion_ID')['Écart']
    rows = []
    for _, x in r.iterrows():
        crit = x.Criteria_Covered.split(';')
        g_crit = float(cg.reindex(crit).mean())
        g = 0.5 * g_crit + 0.5 * float(dg.get(x.Dimension_ID, np.nan))
        if pd.isna(g): raise ValueError('Écart insuffisamment renseigné : '+x.Recommendation_ID)
        t = (LEGAL_PROXIMITY[x.Reference_Country] + x.Institutional_Fit + x.Proportionality) / 3
        f = (x.Legislative_Ease + x.Capacity_Readiness) / 2
        rows.append({'G': g, 'I': float(x.Impact), 'T': t, 'F': f, 'E': float(x.Efficiency)})
    s = pd.DataFrame(rows, index=r.Recommendation_ID)
    out = r.set_index('Recommendation_ID').join(s)
    out = rescore(out, weights or BASE_WEIGHTS)
    out['Horizon'] = out.F.map(horizon)
    return out


def rescore(df, weights):
    w = pd.Series(weights, dtype=float)
    if not np.isfinite(w).all() or (w<0).any() or w.sum()<=0: raise ValueError('Pondération invalide')
    w = w / w.sum()
    df = df.copy()
    df['Score'] = sum(df[k] * w[k] for k in CRITERIA)
    df['Rang'] = df.Score.rank(ascending=False, method='min').astype(int)
    return df.sort_values(['Rang', 'Score'], ascending=[True, False])


def sensitivity(df, draws=2000, seed=7):
    """Rang de chaque recommandation selon des jeux de pondérations alternatifs et tirages aléatoires."""
    ranks = pd.DataFrame({name: rescore(df, w).Rang for name, w in SCENARIOS.items()}).reindex(df.index)
    base = np.array([BASE_WEIGHTS[k] for k in CRITERIA], dtype=float)
    rng = np.random.default_rng(seed)
    sample = rng.dirichlet(base / base.sum() * 20, size=draws)
    sc = df[list(CRITERIA)].to_numpy() @ sample.T
    rk = (-sc).argsort(axis=0).argsort(axis=0) + 1
    stats = pd.DataFrame({'Rang médian': np.median(rk, axis=1), 'Meilleur rang': rk.min(axis=1), 'Moins bon rang': rk.max(axis=1),
                          'Part du top 3 (%)': (rk <= 3).mean(axis=1) * 100, 'Part du top 5 (%)': (rk <= 5).mean(axis=1) * 100},
                         index=df.index)
    return ranks, stats


DEPENDENCIES = {'REC4': ('REC1',), 'REC5': ('REC1',), 'REC12': ('REC1',), 'REC3': ('REC2',), 'REC11': ('REC2',), 'REC9': ('REC2',)}
# Proposed sequencing for this project, not legal prerequisites established by law.
KPI = {'REC1':'Part des prestataires identifiés ayant un agrément', 'REC2':'Délai médian de traitement des dossiers mixtes', 'REC3':'Taux de sortie du sandbox vers un agrément', 'REC4':'Ratio réserves / engagements de remboursement', 'REC5':'Part des transferts soumis à la Travel Rule conformes', 'REC6':'Délai médian de rétablissement après incident', 'REC7':'Part des contrats intelligents concernés audités', 'REC8':'Taux de réclamations résolues dans le délai cible', 'REC9':'Délai médian d’instruction des dossiers', 'REC10':'Part des dossiers dont le périmètre réglementaire est clarifié', 'REC11':'Part des rapports de supervision remis à temps', 'REC12':'Part des prestataires concernés dont la ségrégation est contrôlée'}
SCENARIO_PORTFOLIOS = {'Prudent':['REC2','REC3','REC6','REC11'], 'Équilibré':['REC2','REC3','REC6','REC11','REC9','REC10','REC1','REC12','REC8'], 'Ambitieux':list(KPI)}
# Hypothèses de réalisation, modifiables dans l’interface ; pas des probabilités.

def selected_with_prerequisites(ids):
    chosen=set(ids)
    while True:
        expanded=chosen|{p for r in chosen for p in DEPENDENCIES.get(r,())}
        if expanded==chosen:return chosen
        chosen=expanded


def contribution(a, scored):
    m=common_matrix(a); best=m[FOREIGN].max(axis=1); gap=(best-m.Maroc).clip(lower=0)*100
    counts=m.groupby(level=0).size(); w=pd.Series(DIM_WEIGHTS,dtype=float)
    w=w/w[counts.index].sum()
    out={}
    for rid,x in scored.iterrows():
        mask=m.index.get_level_values('Criterion_ID').isin(x.Criteria_Covered.split(';'))
        sums=gap[mask].groupby(level=0).sum().reindex(counts.index,fill_value=0)
        out[rid]=(sums/counts*w[counts.index]).reindex(sorted(DIM_WEIGHTS),fill_value=0)
    return pd.DataFrame(out).T


def projection(a, scored, n=None, *, selected=None, realization=.5):
    """Scenario on common measured criteria only; union prevents overlap."""
    if not 0<=realization<=1:raise ValueError('Réalisation hors limites')
    ids=scored.sort_values('Rang').head(n).index if selected is None else selected
    ids=set(ids); top=scored.loc[scored.index.isin(ids)].sort_values('Rang')
    m=common_matrix(a); num=m.Maroc.copy(); best=m[FOREIGN].max(axis=1)
    covered={c for s in top.Criteria_Covered for c in s.split(';')}
    hit=m.index.get_level_values('Criterion_ID').isin(covered)
    after=(num+(best-num).clip(lower=0)*hit*realization).rename(num.name)
    def dim(s):return (s.groupby(level=0).mean()*100).reindex(sorted(DIM_WEIGHTS))
    return dim(num),dim(after),top


def pareto(d):
    g=dimension_gaps(d)['Écart']*pd.Series(DIM_WEIGHTS)/100
    g=g.dropna().sort_values(ascending=False); share=g/g.sum()*100 if g.sum()>0 else g*0
    return pd.DataFrame({'Contribution (%)':share,'Cumul (%)':share.cumsum()})


def uncertainty(sc, weights, delta=10, draws=2000, seed=17):
    """Sensitivity to subjective notes, not a statistical confidence interval."""
    rng=np.random.default_rng(seed); w=np.array([weights[k] for k in CRITERIA],dtype=float);w/=w.sum()
    z=sc[list(CRITERIA)].to_numpy(dtype=float)
    noise=rng.uniform(-delta,delta,(draws,len(sc),4)); sample=np.broadcast_to(z,(draws,*z.shape)).copy()
    sample[:,:,1:]=np.clip(sample[:,:,1:]+noise,0,100)
    scores=sample@w; ranks=(-scores).argsort(axis=1).argsort(axis=1)+1
    return pd.DataFrame({'Top 5 (%)':(ranks<=5).mean(axis=0)*100,'Rang médian':np.median(ranks,axis=0)},index=sc.index)


def reference_note(a, row):
    m=criteria_matrix(a).apply(pd.to_numeric,errors='coerce'); ids=row.Criteria_Covered.split(';')
    q=m.loc[m.index.get_level_values('Criterion_ID').isin(ids),FOREIGN].dropna()
    if q.empty:return 'Comparaison de la pratique à approfondir : aucun critère étranger commun.'
    v=q.mean()*100; leaders=' / '.join(v.index[np.isclose(v,v.max())]); ref=row.Reference_Country
    if np.isclose(v[ref],v.max()): return f'Référence alignée sur la meilleure couverture des critères étrangers communs ({len(q)} critères).'
    return f'{ref} : {v[ref]:.0f}/100 contre {v.max():.0f}/100 ({leaders}), sur {len(q)} critères étrangers communs. Choix d’adaptation proposé, à justifier ; le pays le mieux couvert n’est pas automatiquement le plus transposable.'
