"""Comparaison juridique qualitative : pour chaque critère et chaque pays, la règle, le texte, l'article et son statut.
Lecture seule des fichiers du corpus (évaluations, preuves, inventaire des textes)."""
import html
import pandas as pd
from src.comparative_analysis import COUNTRIES, load

BADGES = {'1': ('Complet', '#1F7A5A', '#FFFFFF'), '1.0': ('Complet', '#1F7A5A', '#FFFFFF'), '0.5': ('Partiel', '#F2E3A9', '#0B2B26'),
          '0': ('Absent', '#E9B9A2', '#0B2B26'), '0.0': ('Absent', '#E9B9A2', '#0B2B26'), 'ND': ('Non évalué', '#E3E8E4', '#0B2B26'),
          'NA': ('Non applicable', '#C9D1CC', '#0B2B26')}
UNSPECIFIED = ('préciser', 'à vérifier', '')


def _status_short(s):
    s = str(s)
    return {'En vigueur présumé': 'en vigueur (présumé)', 'En vigueur (date explicitée)': 'en vigueur',
            'Information institutionnelle': 'information institutionnelle'}.get(s, s[:1].lower() + s[1:] if s else 'statut à vérifier')


def _inventory():
    inv = load('regulatory_inventory')
    return inv.set_index('Text_ID')


def references(assessment_id, k=2):
    """Textes cités pour une évaluation : identifiant, article et statut juridique (articles précisés en priorité)."""
    ev = load('evidence')
    ev = ev[ev.Assessment_ID == assessment_id]
    inv = _inventory()
    ev = ev.assign(precis=~ev.Article.str.lower().str.contains('préciser|^$', regex=True)).sort_values('precis', ascending=False)
    out, seen = [], set()
    for _, r in ev.iterrows():
        if r.Text_ID in seen:
            continue
        seen.add(r.Text_ID)
        meta = inv.loc[r.Text_ID] if r.Text_ID in inv.index else None
        name = (meta.Legal_Reference or meta.Title) if meta is not None else r.Text_ID
        art = r.Article if r.precis else 'article à préciser'
        status = _status_short(meta.Legal_Status) if meta is not None else 'statut à vérifier'
        out.append(f'{r.Text_ID} · {name}, {art} — {status}')
        if len(out) == k:
            break
    return out


def cell_html(row):
    label, bg, fg = BADGES.get(str(row.Coverage), ('Non évalué', '#E3E8E4', '#0B2B26'))
    refs = ''.join(f'<div style="font-size:.74rem;color:#4b6a5c;margin-top:4px">{html.escape(t)}</div>' for t in references(row.Assessment_ID))
    return (f'<span style="background:{bg};color:{fg};border-radius:999px;padding:2px 9px;font-size:.74rem;font-weight:600">{label}</span>'
            f'<div style="margin-top:5px" title="{html.escape(str(row.Limitation), quote=True)}">{html.escape(str(row.Legal_Provision))}</div>{refs}')


def dimension_table(a, dim_id):
    """Tableau HTML critère × pays pour une dimension."""
    sub = a[a.Dimension_ID == dim_id]
    crit = sub.drop_duplicates('Criterion_ID').sort_values('Criterion_ID')
    head = ''.join(f'<th>{c}</th>' for c in COUNTRIES)
    rows = []
    for _, c in crit.iterrows():
        cells = []
        for country in COUNTRIES:
            r = sub[(sub.Criterion_ID == c.Criterion_ID) & (sub.Country == country)]
            cells.append(f'<td>{cell_html(r.iloc[0]) if len(r) else "—"}</td>')
        rows.append(f'<tr><th>{html.escape(c.Criterion_ID)} · {html.escape(c.Criterion)}</th>{"".join(cells)}</tr>')
    return f'<div class="legal-wrap"><table><thead><tr><th>Critère</th>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


def inventory_view(country=None):
    inv = load('regulatory_inventory')
    if country:
        inv = inv[inv.Country == country]
    cols = {'Country': 'Pays', 'Text_ID': 'Réf.', 'Legal_Reference': 'Texte', 'Title': 'Intitulé', 'Text_Type': 'Nature', 'Authority': 'Autorité',
            'Publication_Date': 'Publication', 'Effective_Date': 'Entrée en vigueur', 'Legal_Status': 'Statut', 'Scope': 'Champ d’application'}
    return inv[list(cols)].rename(columns=cols).reset_index(drop=True)


def capital_view():
    c = load('capital_examples').copy()
    c['Montant minimum'] = [f'{int(float(m)):,}'.replace(',', ' ') + ' ' + cur for m, cur in zip(c.Minimum, c.Currency)]
    return c.rename(columns={'Country': 'Pays', 'Activity': 'Activité', 'Article': 'Référence', 'Limit': 'Remarque'})[['Pays', 'Activité', 'Montant minimum', 'Référence', 'Remarque']]


def sandbox_table():
    s = load('sandbox_matrix')
    cols = {'Nature': 'Nature', 'Authority': 'Autorité', 'Admission': 'Admission', 'Duration': 'Durée', 'Limits': 'Limites', 'Exit': 'Sortie', 'Implementation': 'Mise en œuvre'}
    head = ''.join(f'<th>{v}</th>' for v in ['Programme'] + list(cols.values()))
    rows = []
    for _, r in s.iterrows():
        cells = ''.join(f'<td>{html.escape(str(r[k]))}</td>' for k in cols)
        rows.append(f'<tr><th>{html.escape(r.Country)} · {html.escape(r.Programme)}</th>{cells}</tr>')
    return f'<div class="legal-wrap"><table style="min-width:980px"><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
