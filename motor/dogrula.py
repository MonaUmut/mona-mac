"""yorumlar.json denetimi: python motor/dogrula.py"""
import json,sys,re,pathlib
from pick import ALL,GR,OKM
def hata(i,n):
    h=[];t=dict(zip(ALL,OKM));fm=dict(zip(ALL,GR))
    if not isinstance(n,dict):return ['kayit nesne degil']
    for c in('ana','yed','sur'):
        if n.get(c) not in t:h.append(f'{c}: bilinmeyen kod {n.get(c)}')
        elif c=='ana' and not t[n[c]]:h.append('ana: duz mac sonucu ana tercih olamaz')
    if len({n.get(c) for c in('ana','yed','sur')})<3:h.append('ana, yed, sur ayni olamaz')
    for c,mn,mx in(('ne',60,900),('bo',20,500)):
        if not isinstance(n.get(c),str) or not mn<=len(n[c])<=mx:h.append(f'{c}: {mn}-{mx} karakter metin olmali')
    if not isinstance(n.get('hb',[]),list) or len(n.get('hb',[]))>4 or not all(isinstance(x,str) and len(x)<=200 for x in n.get('hb',[])):h.append('hb: en cok 4 kisa metin')
    ky=n.get('ky',[])
    if not isinstance(ky,list) or not all(isinstance(x,list) and len(x)==2 and all(isinstance(y,str) for y in x) and re.match(r'https://',x[1]) for x in ky):h.append('ky: [ad, https adresi] listesi olmali')
    return h
if __name__=='__main__':
    K=pathlib.Path(__file__).resolve().parent.parent/'yorum';y=json.load(open(K/'yorumlar.json',encoding='utf8'));m={x['id']:x for x in json.load(open(K/'maclar.json',encoding='utf8'))};n=0
    for i,v in y.items():
        for e in hata(i,v):print(i,'->',e);n+=1
        if i in m and not hata(i,v):
            for c,s in(('ana','ana_ve_yedek_adaylari'),('yed','ana_ve_yedek_adaylari'),('sur','surpriz_adaylari')):
                if v[c] not in {z['kod'] for z in m[i][s]}:print(i,'-> uyari:',c,v[c],'aday listesinde yok')
    print(len(y),'yorum,',n,'hata');sys.exit(n>0)
