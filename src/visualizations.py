import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from src.comparative_analysis import ROOT,COUNTRIES
COLORS=['#B91C1C','#1D4ED8','#15803D','#B45309']
def heat(table,name,title,lo=0,hi=100):
 x=table.apply(pd.to_numeric,errors='coerce'); fig,ax=plt.subplots(figsize=(9,max(4,len(x)*.29))); cmap=plt.get_cmap('RdBu' if lo<0 else 'YlGnBu').copy(); cmap.set_bad('#d9d9d9'); im=ax.imshow(x,aspect='auto',vmin=lo,vmax=hi,cmap=cmap)
 ax.set_xticks(range(len(x.columns)),x.columns); ax.set_yticks(range(len(x)),x.index); ax.set_title(title,pad=14)
 for i in range(len(x)):
  for j in range(len(x.columns)):
   v=x.iloc[i,j]; raw=table.iloc[i,j]; ax.text(j,i,('NA' if raw=='NA' else 'ND') if pd.isna(v) else f'{v:.1f}',ha='center',va='center',fontsize=7,color='black')
 fig.colorbar(im,ax=ax,shrink=.6,label='Score / points selon titre'); save(fig,name)
def save(fig,name):
 fig.text(.02,.015,'Sources : corpus officiel répertorié • 11/12/2026 • exploratoire, ND ≠ 0',fontsize=8); fig.tight_layout(rect=[0,.04,1,1]);
 for ext in ['png','svg']: fig.savefig(ROOT/'outputs'/'figures'/f'{name}.{ext}',dpi=300)
 plt.close(fig)
def generate(t,g,r):
 heat(t['Matrice quantitative'],'01_criteres','Couverture des critères (0–1)',0,1)
 d=t['Couverture par dimension']; heat(d.pivot(index='Dimension_ID',columns='Country',values='coverage').reindex(columns=COUNTRIES),'02_dimensions','Couverture par dimension (%)'); heat(d.pivot(index='Dimension_ID',columns='Country',values='completeness').reindex(columns=COUNTRIES),'03_completude','Complétude (%)')
 heat(g[(g.Base=='Maroc')].pivot(index='Dimension',columns='Comparateur',values='Gap_pp'),'04_ecarts','Écarts au Maroc (points)',-100,100)
 heat(r.pivot(index='Risk',columns='Country',values='Coverage').reindex(columns=COUNTRIES),'05_risques','Contrôles spécifiques (0–1)',0,1)
 x=t['Couverture globale'].set_index('Country').reindex(COUNTRIES); fig,ax=plt.subplots(figsize=(8,5)); ax.bar(x.index,x.completeness,color=COLORS); ax.set_ylim(0,100); ax.set_ylabel('%'); ax.set_title('Complétude du corpus — pas un classement'); save(fig,'06_completude_globale')
