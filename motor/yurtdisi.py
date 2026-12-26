"""Yurt disi oranlari: okuma, denetim, bahisci payini cikarma, korner ve kart beklentisini piyasaya yaklastirma."""
import re,numpy as np
from pick import ALL,IXA,FAM,GR,lgt
from markets import GM,CM
UC=[('MS1','MSX','MS2'),('IY1','IYX','IY2'),('Y21','Y2X','Y22'),('K1','KX','K2'),('C1','CX','C2'),('YG1','YGX','YG2'),('HE1','HEX','HE2'),('HD1','HDX','HD2'),tuple(f'IM{a}{b}' for a in'1X2' for b in'1X2')]
KOD=set(ALL)|{'KX','CX'};PAY=.93  # orani bilinmeyen pazarin varsayilan degeri
AGIRLIK=.5  # korner ve kart beklentisinde piyasanin payi
def es(k):
    """Karsi taraf: KU9.5 <-> KA9.5, KGV <-> KGY"""
    if k in('KGV','KGY'):return 'KGY' if k=='KGV' else 'KGV'
    m=re.match(r'^(|E|D|IY|Y2|K|KE|KD|C|CE|CD)([UA])(\d+\.5)$',k)
    return f"{m[1]}{'A' if m[2]=='U' else 'U'}{m[3]}" if m else {'IYEU':'IYEY','IYEY':'IYEU','IYDU':'IYDY','IYDY':'IYDU'}.get(k)
def paysiz(o):
    """Oranlardan bahisci payi cikarilmis olasiliklar (us yontemi). Tek tarafli oran kullanilmaz."""
    from scipy.optimize import brentq
    f={};G=[g for g in UC if all(k in o for k in g)]+[(k,es(k)) for k in o if es(k) in o and k<es(k)]
    for g in G:
        q=np.array([1/o[k] for k in g]);t=q.sum()
        if not 1<=t<=1.45:continue
        c=brentq(lambda c:(q**c).sum()-1,.5,4) if t>1.0001 else 1
        for k,u in zip(g,q**c):f[k]=float(u)
    return f
def hata(i,n):
    """oranlar.json kaydi denetimi"""
    h=[]
    if not isinstance(n,dict) or not isinstance(n.get('oran'),dict) or not n['oran']:return ['oran sozlugu yok']
    o=n['oran']
    for k,v in o.items():
        if k not in KOD:h.append(f'bilinmeyen kod {k}')
        elif isinstance(v,bool) or not isinstance(v,(int,float)) or not 1.01<=v<=101:h.append(f'{k}: oran 1.01-101 arasinda ondalik sayi olmali')
    if h:return h
    for g in [g for g in UC if all(k in o for k in g)]+[(k,es(k)) for k in o if es(k) in o and k<es(k)]:
        t=sum(1/o[k] for k in g)
        if not .99<=t<=(1.45 if len(g)>3 else 1.22):h.append(f"{'/'.join(g)}: oranlar birbirini tutmuyor (toplam {t:.2f}), taraflar karismis ya da Amerikan orani yanlis cevrilmis olabilir")
    for p in('','K','KE','KD','C'):  # cizgi yukseldikce ust orani artar
        L=sorted((float(re.search(r'\d+\.5',k)[0]),o[k]) for k in o if re.fullmatch(p+r'U\d+\.5',k))
        if any(b[1]<a[1] for a,b in zip(L,L[1:])):h.append(f'{p}U: yuksek cizginin orani dusuk cizgiden kucuk')
    if not(isinstance(n.get('ky'),list) and len(n['ky'])==2 and all(isinstance(x,str) for x in n['ky']) and n['ky'][1].startswith('https://')):h.append('ky: [ad, https adresi] olmali')
    if not re.fullmatch(r'\d{4}-\d\d-\d\d',str(n.get('z',''))):h.append('z: YYYY-AA-GG olmali')
    return h
def oku(d):
    """Gecerli kayitlar. Bozuk olan atlanir, digerleri calisir."""
    r={}
    for i,n in (d.items() if isinstance(d,dict) else []):
        e=hata(i,n)
        if e:print('oranlar.json atlandi',i,e[:2])
        else:r[i]=n['oran']
    return r
def uydur(f,on,hedef,w=AGIRLIK):
    """f(e,d) -> olasiliklar. Beklentiyi hedef olasiliklara uyduran carpanlarin w kadarini uygular."""
    from scipy.optimize import minimize
    ix=[on.index(k) for k in hedef];t=lgt(np.array([hedef[k] for k in hedef]))
    s=minimize(lambda z:((lgt(f(np.exp(z[0]),np.exp(z[1]))[ix])-t)**2).sum()+.15*(z**2).sum(),[0,0],method='Nelder-Mead',options=dict(xatol=.002,fatol=1e-5,maxiter=120)).x
    return np.exp(np.clip(w*s,-.35,.35))
