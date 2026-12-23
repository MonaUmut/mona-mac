"""Isimler ve kimlikler"""
import re,unicodedata
from markets import GM,CM
DN={'Man United':'Manchester United','Man City':'Manchester City',"Nott'm Forest":'Nottingham Forest','Buyuksehyr':'Başakşehir','Goztep':'Göztepe','Fenerbahce':'Fenerbahçe','Besiktas':'Beşiktaş','Genclerbirligi':'Gençlerbirliği','Eyupspor':'Eyüpspor','Kasimpasa':'Kasımpaşa','Corum':'Çorum FK'}
nm=lambda t:DN.get(t,t)
sl=lambda s:re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',s.replace('ı','i')).encode('ascii','ignore').decode().lower()).strip('-')
kimlik=lambda L,gw,h,a:f'{L.lower()}{int(gw)}-{sl(h)}-{sl(a)}'
def name(k,h,a):
    m=re.match(r'^(1X|X2|1|2)&(.+)$',k)
    if m:return {'1':f'{h} kazanır','2':f'{a} kazanır','1X':f'{h} kaybetmez','X2':f'{a} kaybetmez'}[m[1]]+', '+{'U1.5':'1,5 gol üstü','U2.5':'2,5 gol üstü','A3.5':'3,5 gol altı','KG':'karşılıklı gol'}[m[2]]
    return (GM.get(k) or CM[k])[1].replace('{E}',h).replace('{D}',a)
