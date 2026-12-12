"""Comparaison sur périmètre commun, sans imputation ni nouvelles notes juridiques."""
import numpy as np
import pandas as pd
from src.comparative_analysis import COUNTRIES, load
FOREIGN=COUNTRIES[1:]

def matrix(a, field='Coverage', index='Criterion_ID'):
    return a.pivot(index=index,columns='Country',values=field).reindex(columns=COUNTRIES)

def numeric(raw, partial=.5):
    if not 0<=partial<=1: raise ValueError('Codification hors plage')
    n=raw.apply(pd.to_numeric,errors='coerce'); return n.where(n.isin([0,.5,1])).replace(.5,partial)*100

def benchmark(a,partial=.5):
    raw=matrix(a); scores=numeric(raw,partial); common=scores.dropna(); meta=a.drop_duplicates('Criterion_ID').set_index('Criterion_ID')
    dims=meta.Dimension_ID.unique(); rows=[]
    for d in [*dims,'Global']:
        ids=meta.index if d=='Global' else meta.index[meta.Dimension_ID==d]
        z=common.loc[common.index.intersection(ids)]; means=z.mean(); b=means[FOREIGN].max()
        rows.append({'Dimension':d,**means.to_dict(),'n':len(z),'total':len(ids),'Référence':b,'Pays de référence':' / '.join(c for c in FOREIGN if pd.notna(b) and np.isclose(means[c],b)),'Écart':b-means['Maroc']})
    dim=pd.DataFrame(rows).set_index('Dimension'); gaps=common[FOREIGN].sub(common.Maroc,axis=0)
    return raw,scores,common,dim,gaps

# Bundles are explicit proposed interventions, not additional observations or legal ratings.
# Each criterion belongs to at most one bundle to avoid double counting in the scenario.
BUNDLES=[
 ('Sandbox supervisée','Nigéria',['D7.1','D7.2','D7.3','D7.4','D7.5'],'BAM / AMMC','Mettre en place un pilote conjoint avec admission, limites d’exposition, suivi des incidents et sortie.','Confirmer les dispositifs existants ; définir le pouvoir de dérogation et les moyens de supervision.','Délai de traitement ; part des tests terminés ; incidents par cohorte.'),
 ('Agrément proportionné','France',['D2.2','D2.3','D2.4','D2.5'],'BAM / AMMC','Standardiser le dossier, les exigences de gouvernance et les exigences de capital par activité et risque.','Étude de proportionnalité et de coûts ; conserver les protections prudentielles.','Délai médian de décision ; dossiers incomplets ; coût de conformité.'),
 ('Cadre des cryptoactifs et conservation','France',['D4.1','D4.2','D4.3','D4.4'],'BAM / AMMC / législateur','Clarifier la qualification, l’autorisation des prestataires et la séparation des actifs conservés.','Vérifier le droit applicable, le contrôle des changes et la capacité de surveillance.','Part des prestataires autorisés ; incidents de conservation ; réclamations.'),
 ('Supervision coordonnée','Nigéria',['D3.2','D3.3','D3.4','D3.5'],'BAM / AMMC / ANRF','Organiser le partage d’informations, un reporting commun et la coordination des contrôles.','Vérifier les conventions existantes et les compétences institutionnelles.','Délai de transmission ; contrôles conjoints ; incidents traités.'),
 ('Protection et résilience','France',['D6.2','D6.3','D6.5'],'BAM / AMMC / DGSSI','Renforcer les recours, la protection des fonds, la continuité et la notification des incidents.','Adapter les obligations au périmètre des acteurs et aux capacités locales.','Délai de résolution des plaintes ; incidents ; pertes liées aux fonds clients.'),
 ('Stablecoins : réserves et remboursement','Nigéria',['D4.5'],'BAM / Office des Changes','Prévoir des exigences de réserves, de liquidité et de remboursement par catégorie autorisée.','Clarifier le régime de licence et le traitement des devises.','Couverture des réserves ; délai de remboursement ; écarts de liquidité.'),
 ('Crédit numérique','Nigéria',['D1.3'],'BAM','Préciser les exigences applicables au crédit distribué numériquement, selon le statut des acteurs.','Vérifier le périmètre et les obligations existantes.','Coût total du crédit ; plaintes ; incidents de conformité.'),
 ('Prêt DeFi et acteurs identifiables','Nigéria',['D5.3'],'BAM / AMMC / législateur','Étudier un cadre ciblant les acteurs identifiables qui organisent ou contrôlent le prêt DeFi.','Vérifier le champ des mécanismes étrangers et distinguer protocole autonome et intermédiaire.','Incidents de prêt ; contrôles de sécurité ; exposition des utilisateurs.')]

def recommendations(a,partial=.5):
    raw,scores,common,dim,gaps=benchmark(a,partial); rows=[]; eligible=set(raw.index)
    for name,ref,ids,authority,action,condition,kpi in BUNDLES:
        scope=[i for i in ids if i in eligible]; comparable=[i for i in scope if i in common.index]
        if not scope: continue
        delta=gaps.loc[comparable,ref].clip(lower=0); positive=delta[delta>0]; total=float(positive.sum()); n=len(comparable)
        rows.append({'Réforme':name,'Référence':ref,'Critères':scope,'Comparables':n,'Écarts positifs':len(positive),'Écart moyen':total/n if n else np.nan,'Points cumulés':total if n else np.nan,'Gain global maximal':total/len(common) if n else np.nan,'Autorité':authority,'Action':action,'Conditions':condition,'Indicateurs':kpi,'Deltas':positive.to_dict()})
    return pd.DataFrame(rows).sort_values('Points cumulés',ascending=False,na_position='last').reset_index(drop=True) if rows else pd.DataFrame()

def scenario(a,selected,fraction,partial=.5):
    if not 0<=fraction<=1: raise ValueError('Fraction hors plage')
    _,_,common,dim,gaps=benchmark(a,partial); rec=recommendations(a,partial)
    before=common.Maroc.copy(); after=before.copy(); frontier=common[FOREIGN].max(axis=1)
    if not rec.empty:
        for row in rec[rec['Réforme'].isin(selected)].itertuples(index=False,name=None):
            for i,delta in row[-1].items(): after.loc[i]=max(after.loc[i],before.loc[i]+fraction*delta)
    gap=(frontier-before).clip(lower=0).sum(); remaining=(frontier-after).clip(lower=0).sum()
    return {'before':before.mean(),'after':after.mean(),'frontier':frontier.mean(),'reduction':100*(gap-remaining)/gap if gap else np.nan,'detail':pd.DataFrame({'Actuel':before,'Scénario':after,'Frontière':frontier})}

def sensitivity(a):
    out=[]
    for p in [.25,.5,.75]:
        r=recommendations(a,p)
        if not r.empty:
            s=r.set_index('Réforme')['Points cumulés'];out.append(s.rank(method='min',ascending=False).rename(f'{int(p*100)} %'))
    return pd.concat(out,axis=1) if out else pd.DataFrame()
