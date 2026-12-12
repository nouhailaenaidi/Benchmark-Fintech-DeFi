import html
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from src.comparative_analysis import COUNTRIES, assessments, load
from src.risk_analysis import risks
from src.benchmark_ux import benchmark, numeric, matrix, recommendations, scenario, sensitivity
from components.interface_palette import apply_interface_palette
COLORS=['#0B2B26','#235347','#59866B','#8EB69B']
NAMES={'Maroc':'Maroc','France':'France / UE','Nigéria':'Nigéria','Égypte':'Égypte'}
DIMS=load('criteria').drop_duplicates('Dimension_ID').set_index('Dimension_ID').Dimension.to_dict()
CRIT=load('criteria').set_index('Criterion_ID').Criterion.to_dict()
SCALE=[[0,'#D9A5A5'],[.5,'#F1D8A4'],[1,'#65A98C']]
NAV_CSS='''<style>
[data-testid="stSidebar"] {background:linear-gradient(155deg,#235347 0%,#163832 30%,#0B2B26 78%,#051F20 100%);border-right:1px solid #8EB69B55;}
[data-testid="stSidebarNav"] {display:none;}
[data-testid="stSidebar"] [data-testid="stPageLink"] a {border:1px solid transparent;border-radius:13px;padding:12px 10px;margin:3px 0;min-height:46px;color:#DAF1DE;background:#8EB69B12;}
[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {background:#235347;border-color:#8EB69B55;}
[data-testid="stSidebar"] [data-testid="stPageLink"] a[aria-current="page"] {background:#F5F8F5;color:#051F20;border-radius:24px 0 0 24px;}
[data-testid="stSidebar"] [data-testid="stPageLink"] a[aria-current="page"] * {color:#051F20!important;}
[data-testid="stSidebar"] [data-testid="stPageLink"] a p {color:inherit;font-size:.88rem;font-weight:600;}
[data-testid="stSidebar"] [data-testid="stPageLink"] a [data-testid="stIconMaterial"] {color:inherit;}
.nav-brand{display:flex;align-items:center;gap:11px;padding:14px 4px 20px;color:#DAF1DE;}
.nav-logo{background:#8EB69B55;border:1px solid #8EB69B;border-radius:50%;width:42px;height:42px;display:grid;place-items:center;font-size:21px;color:white;}
.nav-brand b{font-size:1.12rem;letter-spacing:-.04em;color:white;}.nav-brand small{display:block;color:#DAF1DE;font-size:.72rem;}
.nav-label{color:#8EB69B;font-size:.68rem;font-weight:700;letter-spacing:.13em;margin:12px 4px 3px;}
.block-container{max-width:1440px;padding-top:2.1rem;}.bm-hero{padding:25px 27px;margin-bottom:18px;}.bm-hero h1{font-size:clamp(1.5rem,3vw,2.1rem);}
[data-testid="stMetric"]{min-height:112px;}
</style>'''

def init():
    apply_interface_palette();st.markdown(NAV_CSS,unsafe_allow_html=True)

def hero(title,sub):
    st.markdown(f'<div class="bm-hero"><div><h1>{html.escape(title)}</h1><p>{html.escape(sub)}</p></div></div>',unsafe_allow_html=True)
    st.caption(('Périmètre validé humainement uniquement.' if st.session_state.get('mode')=='final' else 'Évaluations documentaires exploratoires, non certifiées.')+' Les scores mesurent la couverture des mécanismes, pas leur efficacité réelle.')

def context():
    a=assessments(st.session_state.get('mode','exploratory')); return a[a.Dimension_ID.isin(st.session_state.get('dimensions',list(DIMS)))].copy()

def chart(fig, height=None):
    fig.update_layout(template='benchmark_green',height=height or 420,margin=dict(l=12,r=15,t=35,b=20),font=dict(size=13),legend=dict(orientation='h',y=1.12),hoverlabel=dict(namelength=-1))
    st.plotly_chart(fig,width='stretch',theme=None,config={'displaylogo':False,'responsive':True})

def labels(index): return [f'{x} · {CRIT.get(x,DIMS.get(x,x))}' if x in CRIT or x in DIMS else str(x) for x in index]

def heat(data,raw=None,div=False,rank=False,axis_labels=None):
    if data.empty or not len(data.columns):st.info('Aucune observation comparable.');return
    d=data.copy(); d.columns=[NAMES.get(c,c) for c in d.columns]; y=axis_labels or labels(d.index); z=d.to_numpy(dtype=float)
    scale=[[0,'#B91C1C'],[.5,'#F5F8FC'],[1,'#214E83']] if div else ([[0,'#235347'],[1,'#DAF1DE']] if rank else SCALE)
    lo,hi=(-100,100) if div else ((1,max(2,float(np.nanmax(z)))) if rank and np.isfinite(z).any() else (0,100))
    fig=go.Figure(go.Heatmap(z=z,x=list(d.columns),y=y,zmin=lo,zmax=hi,colorscale=scale,xgap=4,ygap=4,hoverongaps=False,colorbar=dict(title='Rang' if rank else ('pts' if div else '%'),thickness=12)))
    fig.update_layout(plot_bgcolor='#E5EFE8');fig.update_yaxes(autorange='reversed',automargin=True);fig.update_xaxes(side='top')
    for i,row in enumerate(z):
        for j,v in enumerate(row):
            txt=(str(raw.iloc[i,j]) if raw is not None else 'ND') if np.isnan(v) else (f'{v:.0f}' if rank else f'{v:+.0f}' if div else f'{v:.0f}')
            color='#FFFFFF' if (div and abs(v)>65) or (rank and v<=2) else '#051F20'
            fig.add_annotation(x=d.columns[j],y=y[i],text=txt,showarrow=False,font=dict(size=13,color=color))
    chart(fig,max(280,len(y)*40+85))

def bars(d):
    fig=go.Figure()
    for c,col in zip(COUNTRIES,COLORS):fig.add_bar(name=NAMES[c],x=d[c],y=labels(d.index),orientation='h',marker_color=col,text=d[c].map(lambda x:f'{x:.0f}' if pd.notna(x) else ''),textposition='auto')
    fig.update_layout(barmode='group');fig.update_yaxes(autorange='reversed');fig.update_xaxes(range=[0,105],title='Couverture (%)');chart(fig,max(320,len(d)*100))

def gap_chart(dim):
    d=dim.drop(index='Global',errors='ignore').dropna(subset=['Écart']).sort_values('Écart');fig=go.Figure(go.Bar(x=d['Écart'],y=labels(d.index),orientation='h',marker_color='#235347',text=[f'{v:+.0f} pts' for v in d['Écart']],textposition='outside',customdata=d['Pays de référence'],hovertemplate='%{y}<br>%{x:.1f} pts<br>%{customdata}<extra></extra>'));fig.update_xaxes(title='Écart par rapport au meilleur pays étranger de la dimension',range=[min(-5,d['Écart'].min()-10) if len(d) else -5,115]);chart(fig,max(320,len(d)*48+80))

def download(df,name):st.download_button('Exporter les résultats CSV',df.to_csv(index=True).encode('utf-8-sig'),name+'.csv','text/csv',key='export_'+name)

def page_home():
    hero('Fintech & DeFi — benchmark international','Maroc · France / UE · Nigéria · Égypte | Diagnostic comparatif et décision')
    a=context();raw,scores,common,dim,gaps=benchmark(a);g=dim.loc['Global']; cols=st.columns(4)
    for col,c in zip(cols,COUNTRIES):col.metric(NAMES[c],f'{g[c]:.1f} %' if pd.notna(g[c]) else 'ND',help='Même périmètre de critères numériques pour les quatre pays.')
    st.caption(f'{len(common)} critères communs sur {len(raw)} · {int(scores.notna().sum().sum())} évaluations numériques · {int((raw=="ND").sum().sum())} ND · {int((raw=="NA").sum().sum())} NA. Pondération égale par critère.')
    st.subheader('Positionnement par dimension');d=dim.drop(index='Global');heat(d[COUNTRIES]);
    st.subheader('Où concentrer les réformes ?');gap_chart(dim)
    if len(common):
        top=d['Écart'].idxmax();st.markdown(f'**Écart dimensionnel maximal : {DIMS[top]} — {d.loc[top,"Écart"]:.0f} points**, référence : {d.loc[top,"Pays de référence"]}. Ce résultat identifie une priorité de diagnostic, pas une preuve d’efficacité.')
    st.page_link('views/09_decision.py',label='Consulter les recommandations pour le Maroc',icon=':material/arrow_forward:')

def page_countries():
    hero('Cadres nationaux & agréments','Comparer les mécanismes d’accès, de supervision et de qualification, sans reproduire les textes.')
    a=context();raw,scores,common,dim,gaps=benchmark(a); sub=dim.drop(index='Global');bars(sub)
    st.subheader('Profil des activités et de l’accès au marché'); ids=[i for i in raw.index if i.startswith(('D1.','D2.','D3.'))];heat(scores.loc[ids],raw.loc[ids]);st.caption('0 : absence documentée du mécanisme précis · 50 : couverture partielle · 100 : explicite · ND : non documenté · NA : non applicable.')

def page_matrix():
    hero('Matrice comparative','Lecture croisée des critères et des quatre juridictions.')
    a=context();raw,scores,common,dim,gaps=benchmark(a); choice=st.selectbox('Périmètre matriciel',['Tous les critères sélectionnés','Critères communs uniquement']); d=scores if choice.startswith('Tous') else common
    heat(d,raw.loc[d.index]);st.caption('0 / 50 / 100 : absence documentée / partielle / explicite. ND et NA sont distincts des zéros.');download(raw,'matrice_comparative')

def page_gaps():
    hero('Écarts réglementaires','Mesurer les écarts du Maroc sur des critères strictement comparables.')
    a=context();raw,scores,common,dim,gaps=benchmark(a);gap_chart(dim);st.subheader('Matrice des écarts bilatéraux');heat(gaps,div=True);st.caption('Valeur positive : couverture étrangère supérieure ; valeur négative : avance du Maroc. Seuls les critères communs sont affichés.');download(gaps,'ecarts_bilateraux')
    st.subheader('Frontière de référence par critère');front=common[COUNTRIES[1:]].max(axis=1); data=pd.DataFrame({'Maroc':common.Maroc,'Meilleur étranger':front});heat(data);st.caption('La frontière combine les meilleures couvertures observées et ne représente pas un pays réel.')

def page_risks():
    hero('Protection & maîtrise des risques','Couverture des contrôles réglementaires, sans estimation fictive de probabilité ou de pertes.')
    r=risks(st.session_state.get('mode','exploratory'));raw=matrix(r,index='Risk');scores=numeric(raw);heat(scores,raw,axis_labels=list(raw.index));st.caption('100 = contrôle explicite ; 50 = partiel ; 0 = absence documentée. ND et NA ne sont pas des risques nuls.')
    a=context();raw,scores,common,dim,gaps=benchmark(a);ids=[i for i in raw.index if i.startswith(('D6.','D8.'))];st.subheader('Protection des utilisateurs et intégrité financière');heat(scores.loc[ids],raw.loc[ids]);download(matrix(r,index='Risk'),'couverture_risques')

def page_innovation():
    hero('Innovation & sandboxes','Comparer la couverture des étapes d’un parcours d’expérimentation supervisé.')
    a=context();raw,scores,common,dim,gaps=benchmark(a);ids=[i for i in raw.index if i.startswith('D7.')];heat(scores.loc[ids],raw.loc[ids]);st.subheader('Parcours comparé');
    if ids: bars(dim.loc[['D7']])
    if st.session_state.get('mode','exploratory')=='exploratory':
        # Display concise functional distinctions; no legal citations or legal text.
        c=st.columns(4)
        for col,country,kind,detail in zip(c,COUNTRIES,['Orientation','Pilote sectoriel','Test supervisé','Test sectoriel'],['Qualification puis orientation vers agrément','Infrastructure de marché DLT','Admission, limites, suivi, sortie','Dispositifs bancaire et non bancaire']):
            with col:
                with st.container(border=True):st.markdown('**'+NAMES[country]+'**');st.markdown('**'+kind+'**');st.write(detail)
    st.caption('La couverture d’un parcours ne mesure ni le taux de réussite ni le nombre de startups admises.')

PRACTICES={
 'Sandbox supervisée':'Parcours de tests supervisés avec paramètres d’exposition, reporting et plan de sortie.',
 'Agrément proportionné':'Autorisations sectorielles, exigences de capital et de gouvernance différenciées selon les activités.',
 'Cadre des cryptoactifs et conservation':'Qualification par catégorie, autorisation des prestataires et garde des actifs clients.',
 'Supervision coordonnée':'Répartition des compétences par activité et articulation des autorisations mixtes.',
 'Protection et résilience':'Gestion des plaintes, ségrégation des fonds et obligations de résilience numérique.',
 'Stablecoins : réserves et remboursement':'Exigences de réserves, liquidité et remboursement selon les catégories.',
 'Crédit numérique':'Autorisation et obligations propres aux prestataires de crédit numérique.',
 'Prêt DeFi et acteurs identifiables':'Encadrement de certains mécanismes de prêt et des acteurs exerçant un contrôle identifiable.'}

def page_decision():
    hero('Recommandations pour le Maroc','Transformer les écarts en réformes ciblées, testables et mesurables.')
    if st.session_state.get('mode')=='final':st.info('Les recommandations proposées n’ont pas fait l’objet d’une validation humaine distincte. Consulter le mode documentaire.');return
    a=context();rec=recommendations(a);raw,scores,common,dim,gaps=benchmark(a)
    if rec.empty or common.empty:st.info('Pas de recommandation chiffrable dans cette sélection.');return
    ranked=rec[rec['Points cumulés']>0].copy();
    if ranked.empty:st.info('Aucun écart positif sur les mécanismes associés.');return
    st.subheader('Priorités selon le potentiel de rattrapage');d=ranked.sort_values('Gain global maximal');fig=go.Figure(go.Bar(x=d['Gain global maximal'],y=d['Réforme'],orientation='h',marker_color='#235347',text=d['Gain global maximal'].map(lambda x:f'+{x:.1f} pts'),textposition='outside',customdata=d['Référence'],hovertemplate='%{y}<br>%{x:.2f} pts de couverture globale<br>%{customdata}<extra></extra>'));fig.update_xaxes(title='Gain maximal conditionnel sur le périmètre commun',range=[0,max(d['Gain global maximal'])*1.3]);chart(fig,max(340,len(d)*48+100));st.caption('Ordre fondé sur les écarts positifs face au pays de référence et leur nombre. Ce n’est pas un classement coût-bénéfice ni une estimation économique.')
    st.subheader('Matrice de décision : ampleur × étendue')
    ranked['Rang']=ranked['Points cumulés'].rank(method='min',ascending=False).astype(int)
    fig=go.Figure()
    for (x,y),group in ranked.groupby(['Écart moyen','Écarts positifs'],sort=False):
        desc='<br>'.join(f'{row["Rang"]}. {row["Réforme"]} · {row["Référence"]}' for _,row in group.iterrows())
        fig.add_trace(go.Scatter(x=[x],y=[y],mode='markers+text',text=[' / '.join(map(str,group['Rang'].unique()))+(' ×'+str(len(group)) if len(group)>1 else '')],textposition='top center',marker=dict(size=18+4*(len(group)-1),color='#235347',line=dict(color='#8EB69B',width=2)),hovertext=[desc],hovertemplate='%{hovertext}<br>Écart moyen : %{x:.1f} pts<br>Critères : %{y}<extra></extra>',showlegend=False))
    fig.add_vline(x=50,line_dash='dot',line_color='#8EB69B');fig.add_hline(y=2.5,line_dash='dot',line_color='#8EB69B');fig.update_xaxes(title='Écart moyen sur critères comparables (pts)',range=[-5,110]);fig.update_yaxes(title='Nombre de critères en écart',range=[0,6],dtick=1);chart(fig,360)
    st.caption('Repères visuels : 50 points et 2,5 critères, non seuils réglementaires. Les ex æquo partagent leur rang ; les points superposés sont regroupés (× nombre de réformes).')
    options=ranked['Réforme'].tolist();choice=st.selectbox('Examiner une réforme',options,format_func=lambda x:f'{int(ranked.loc[ranked["Réforme"]==x,"Rang"].iloc[0]):02d} · {x}');r=ranked.loc[ranked['Réforme']==choice].iloc[0];ids=r['Critères'];p=r['Référence'];st.markdown(f'**Référence : {NAMES[p]} · {r["Écarts positifs"]} critères en écart sur {r["Comparables"]} comparables**');heat(scores.loc[ids,['Maroc',p]],raw.loc[ids,['Maroc',p]]);c1,c2=st.columns(2)
    with c1:
        with st.container(border=True):st.markdown('**Pratique étrangère retenue**');st.write(PRACTICES[choice]);st.markdown('**Action proposée**');st.write(r['Action']);st.markdown('**Responsables pressentis**');st.write(r['Autorité'])
    with c2:
        with st.container(border=True):st.markdown('**Conditions de transfert**');st.write(r['Conditions']);st.markdown('**Indicateurs de suivi**');st.write(r['Indicateurs'])
    st.subheader('Robustesse de la priorisation');s=sensitivity(a).reindex(options);heat(s,rank=True,axis_labels=list(s.index));st.caption('Rang obtenu quand une couverture partielle vaut 25 %, 50 % ou 75 %. Rang 1 = potentiel de rattrapage le plus élevé ; les ex æquo sont conservés.')
    st.subheader('Simulation de rattrapage');selected=st.multiselect('Réformes à simuler',options,default=options[:1]);fraction=st.slider('Part des écarts positifs supposée comblée (%)',0,100,50,5);sim=scenario(a,selected,fraction/100);c=st.columns(3);c[0].metric('Couverture actuelle',f'{sim["before"]:.1f} %');c[1].metric('Couverture simulée',f'{sim["after"]:.1f} %',f'+{sim["after"]-sim["before"]:.1f} pts');c[2].metric('Réduction de l’écart à la frontière',f'{sim["reduction"]:.1f} %' if pd.notna(sim['reduction']) else 'ND');fig=go.Figure(go.Bar(x=[sim['before'],sim['after'],sim['frontier']],y=['Actuel','Scénario','Frontière composite'],orientation='h',marker_color=['#0B2B26','#59866B','#8EB69B'],text=[f'{sim[x]:.1f} %' for x in ['before','after','frontier']],textposition='auto'));fig.update_xaxes(range=[0,105]);chart(fig,230);st.caption('Hypothèse de simulation, sans prévision d’impact réel. Aucun critère compté deux fois.')
    detail=sim['detail'].copy();detail['Dimension']=[i.split('.')[0] for i in detail.index];by=detail.groupby('Dimension').mean();st.subheader('Matrice de couverture après réforme');heat(by)
    st.subheader('Pistes non classées ou à instruire');
    for cid,text in [('D8.5','Traçabilité des prestataires crypto'),('D5.5','Gouvernance DAO'),('D5.2','Audit des smart contracts')]:
        if cid in raw.index:
            status=raw.loc[cid,'Maroc'];st.write(f'{text} — Maroc : {status}. À instruire séparément ; aucun gain n’est imputé à cette piste.')
    download(rec.drop(columns=['Deltas','Critères']),'recommandations')
