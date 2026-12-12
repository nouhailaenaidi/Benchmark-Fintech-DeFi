from src.comparative_analysis import load
from services.store import overlay,DB
def risks(mode='exploratory',path=DB):
 a=load('risk_controls');a['Control_ID']=a.Country+'-'+a.Risk_ID;return overlay(a,'Control_ID',mode,path)
