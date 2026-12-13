import numpy as np
import pandas as pd
from src.comparative_analysis import assessments, load
from src.benchmark_engine import (dimension_scores, maturity_index, dimension_gaps, scoring, rescore, sensitivity, projection,
                                  criteria_matrix, BASE_WEIGHTS, DIM_WEIGHTS, SCENARIOS)

A = assessments('exploratory')

def test_weights_sum_to_100():
    assert sum(DIM_WEIGHTS.values()) == 100
    for w in [BASE_WEIGHTS, *SCENARIOS.values()]:
        assert sum(w.values()) == 100

def test_dimension_scores_bounds_and_maroc_gaps():
    d = dimension_scores(A)
    assert d.shape == (8, 4) and d.min().min() >= 0 and d.max().max() <= 100
    g = dimension_gaps(d)
    assert (g['Écart'] >= 0).all() and g.loc['D7', 'Écart'] == 100 and g.loc['D8', 'Écart'] == 0

def test_maturity_index_matches_manual_weighted_mean():
    d = dimension_scores(A)
    w = pd.Series(DIM_WEIGHTS, dtype=float)
    assert abs(maturity_index(d)['France'] - (d['France'] * w).sum() / w.sum()) < 1e-9

def test_scoring_complete_and_ranked():
    s = scoring(A)
    assert len(s) == 12 and s.Rang.min() == 1
    assert s[['G', 'I', 'T', 'F', 'E', 'Score']].apply(lambda c: c.between(0, 100)).all().all()
    assert set(s.Criteria_Covered.str.split(';').explode()) <= set(A.Criterion_ID)
    assert s.loc['REC3', 'G'] == 100 and s.loc['REC3', 'Rang'] == 1

def test_rescore_is_scale_invariant_and_reorders():
    s = scoring(A)
    assert (rescore(s, {k: v * 2 for k, v in BASE_WEIGHTS.items()}).index == s.sort_values('Rang').index).all()
    f = rescore(s, {'G': 0, 'I': 0, 'T': 0, 'F': 100, 'E': 0})
    assert f.iloc[0].F == s.F.max()

def test_sensitivity_reproducible_and_consistent():
    s = scoring(A)
    r1, st1 = sensitivity(s)
    r2, st2 = sensitivity(s)
    pd.testing.assert_frame_equal(st1, st2)
    assert (r1['Référence'] == s.Rang.reindex(r1.index)).all()
    assert st1['Part du top 5 (%)'].between(0, 100).all()

def test_projection_monotonic():
    s = scoring(A)
    prev = None
    for n in (0, 3, 6, 12):
        b, af, _ = projection(A, s, n)
        m = maturity_index(pd.DataFrame({'Maroc': af}))['Maroc']
        assert prev is None or m >= prev - 1e-9
        prev = m
    b0, a0, _ = projection(A, s, 0)
    pd.testing.assert_series_equal(b0, a0)

def test_corpus_untouched_shape():
    assert criteria_matrix(A).shape == (40, 4)
    assert len(load('regulatory_assessment')) == 160


def test_common_and_convention():
    from src.benchmark_engine import common_matrix, criterion_gaps
    m=common_matrix(A); assert m.notna().all().all()
    g=criterion_gaps(A); c=g[g['Convention 50']]
    assert (c['Écart']==50).all()
    assert set(c.Maroc)<= {'ND','NA'}
    assert not c['Comparable'].any()


def test_contribution_union_and_uncertainty():
    from src.benchmark_engine import contribution, selected_with_prerequisites, uncertainty, pareto
    s=scoring(A); c=contribution(A,s); assert (c>=0).all().all()
    assert 'REC1' in selected_with_prerequisites(['REC5'])
    b,af,_=projection(A,s,selected=['REC1','REC1'],realization=1)
    _,af2,_=projection(A,s,selected=['REC1'],realization=1)
    pd.testing.assert_series_equal(af,af2)
    assert abs(pareto(dimension_scores(A))['Contribution (%)'].sum()-100)<1e-8
    assert uncertainty(s,BASE_WEIGHTS,delta=10,draws=20)['Top 5 (%)'].between(0,100).all()


def test_legal_matrix_covers_every_criterion_and_country():
    from src.legal_matrix import dimension_table, inventory_view, capital_view, sandbox_table
    from src.comparative_analysis import COUNTRIES
    html = ''.join(dimension_table(A, d) for d in sorted(set(A.Dimension_ID)))
    assert html.count('<tr><th>') - len(set(A.Dimension_ID)) == 40
    assert all(c in html for c in COUNTRIES)
    assert len(inventory_view()) > 100 and len(capital_view()) > 0 and 'Programme' in sandbox_table()
