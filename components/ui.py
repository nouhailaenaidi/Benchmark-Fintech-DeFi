import streamlit as st
import pandas as pd
import html
import plotly.express as px
import plotly.graph_objects as go
from src.comparative_analysis import load,assessments,filtered,COUNTRIES
from src.risk_analysis import risks
from services.store import version,revision
from components.interface_palette import install_theme, apply_interface_palette
COLORS=dict(zip(COUNTRIES,['#0B2B26','#235347','#59866B','#8EB69B']))

def chart(fig, **kwargs):
 # Explicit theme preserves the analytical colours set on individual traces.
 kwargs.setdefault('width','stretch'); kwargs.setdefault('theme',None)
 return st.plotly_chart(fig,**kwargs)
@st.cache_data(show_spinner=False)
def cached(mode,version_key,revision_key):return assessments(mode),risks(mode)
def context():
 a,r=cached(st.session_state.mode,version(),revision());return filtered(a,st.session_state.countries,st.session_state.dimensions),r[r.Country.isin(st.session_state.countries)].copy()
def table(df,**kw):
 st.dataframe(df,width='stretch',**kw)
def csv(df,key):st.download_button('Exporter CSV',df.to_csv(index=True).encode('utf-8-sig'),key+'.csv','text/csv',key='csv_'+key)
def heat(df,title,low=0,high=100,div=False):
 if df.empty:st.info('Aucune donnée pour cette sélection.');return
 nums=df.apply(pd.to_numeric,errors='coerce');raw=df.fillna('ND').astype(str)
 labels=[[raw.iat[i,j] if pd.isna(nums.iat[i,j]) else f'{nums.iat[i,j]:.1f}' for j in range(len(df.columns))] for i in range(len(df))]
 # Distinct score scale; ND and NA remain labelled gaps, never zero.
 scale=[[0,'#D9A5A5'],[.5,'#F1D8A4'],[1,'#65A98C']] if not div else [[0,'#B91C1C'],[.5,'#F5F8FC'],[1,'#214E83']]
 fig=go.Figure(go.Heatmap(z=nums.to_numpy(),x=list(df.columns),y=list(df.index),zmin=low,zmax=high,colorscale=scale,colorbar={'title':'points' if div else 'score'},hoverongaps=False))
 fig.update_layout(title=title,height=max(330,len(df)*29+120),plot_bgcolor='#E3E7ED',margin=dict(l=20,r=20,t=65,b=25))
 fig.update_yaxes(autorange='reversed')
 for i,y in enumerate(df.index):
  for j,x in enumerate(df.columns):
   n=nums.iat[i,j]; color='#FFFFFF' if div and pd.notna(n) and abs(n)>65 else '#15335D'
   fig.add_annotation(x=x,y=y,text=labels[i][j],showarrow=False,font=dict(size=11,color=color))
 chart(fig)
def sources(ids):
 inv=load('regulatory_inventory');ids=set(ids);z=inv[inv.Text_ID.isin(ids)]
 if not z.empty:table(z[['Text_ID','Legal_Reference','Authority','Legal_Status','Official_URL','Provenance']],hide_index=True,column_config={'Official_URL':st.column_config.LinkColumn('Source officielle / provenance')})
def evidence(aid):
 a,_=context();q=a[a.Assessment_ID==aid]
 if q.empty:return
 r=q.iloc[0];st.markdown('**'+r.Country+' — '+r.Criterion+'**');st.write(r.Legal_Provision);st.caption(f'{r.Coverage} · {r.Review_Status} · {r.Limitation}')
 if r.Human_Evidence:st.write('Validation : '+r.Human_Reason+' | '+r.Human_Evidence)
 ev=load('evidence');z=ev[ev.Assessment_ID==aid];st.caption('Corpus documentaire : les preuves historiques ne sont pas automatiquement validées.');table(z[['Text_ID','Article','French_Summary','Verification_Status','Official_URL']],hide_index=True,column_config={'Official_URL':st.column_config.LinkColumn('Source')});sources(z.Text_ID)
def title(t,sub):
 st.title(t);st.caption(sub)
 st.caption(''+('Évaluations documentaires proposées, non certifiées' if st.session_state.mode=='exploratory' else 'Périmètre des évaluations validées humainement'))
def final_guard():
 if st.session_state.mode=='final':st.caption('Analyse documentaire disponible dans le mode de consultation générale (Qualité des données). Aucune conclusion non validée n’est affichée dans ce mode.');st.stop()

def dimension_names():
 return load('criteria').drop_duplicates('Dimension_ID').set_index('Dimension_ID').Dimension.to_dict()

def style():
 st.markdown("""<style>
 .legal-wrap {overflow:auto;max-height:720px;border:1px solid #B9D2C0;border-radius:10px;background:#FFFFFF;margin:.5rem 0 1rem;}
 .legal-wrap table {border-collapse:separate;border-spacing:0;width:100%;table-layout:fixed;min-width:640px;font-size:.86rem;line-height:1.5;}
 .legal-wrap th,.legal-wrap td {padding:11px 12px;text-align:left;vertical-align:top;border-bottom:1px solid #DCE8DF;border-right:1px solid #E5EFE8;white-space:normal;overflow-wrap:anywhere;word-break:normal;min-width:0;}
 .legal-wrap thead th {background:#235347;color:#FFFFFF;position:sticky;top:0;z-index:2;}
 .legal-wrap tbody th {background:#DAF1DE;color:#163832;position:sticky;left:0;z-index:1;}
 .legal-wrap tbody tr:nth-child(even) td {background:#F3F8F4;}
 .legal-wrap thead th:first-child {width:18%;left:0;z-index:3;background:#163832;}
 .legal-wrap tbody td {color:#051F20;}
 .legal-wrap th:last-child,.legal-wrap td:last-child {border-right:0;}
 .legal-wrap:focus-visible {outline:2px solid #235347;outline-offset:2px;}
 @media(max-width:800px){.legal-wrap table{min-width:640px;}}
 </style>""",unsafe_allow_html=True)

def wrapped(df,index_label='Critère'):
 if df.empty:st.info('Aucune donnée pour cette sélection.');return
 # All corpus content is HTML-escaped before rendering.
 esc=lambda v:html.escape(str(v) if pd.notna(v) else 'ND').replace('\n','<br>')
 parts=['<div class="legal-wrap" tabindex="0"><table><thead><tr><th scope="col">'+esc(index_label)+'</th>']
 parts.extend('<th scope="col">'+esc(c)+'</th>' for c in df.columns);parts.append('</tr></thead><tbody>')
 for idx,row in df.iterrows():
  label=' — '.join(map(str,idx)) if isinstance(idx,tuple) else idx
  parts.append('<tr><th scope="row">'+esc(label)+'</th>'+''.join('<td>'+esc(x)+'</td>' for x in row)+'</tr>')
 parts.append('</tbody></table></div>');st.markdown(''.join(parts),unsafe_allow_html=True)

def qualitative(a):
 p=a.pivot(index=['Criterion_ID','Criterion'],columns='Country',values='Legal_Provision')
 p=p.reindex(columns=[x for x in COUNTRIES if x in p.columns]);p.index=p.index.get_level_values('Criterion');return p

def code_legend():
 st.caption('1 — explicite · 0,5 — partielle · 0 — absence documentée · ND — non vérifié · NA — non applicable. La couverture ne mesure pas l’ouverture ni l’efficacité.')

def qualitative_table(df, index_label='Critère'):
 # Compatibilité avec les vues installées avant la refonte Green.
 return wrapped(df, index_label)
