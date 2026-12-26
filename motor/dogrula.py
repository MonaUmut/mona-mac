"""yorumlar.json denetimi: python motor/dogrula.py"""
import json,sys,re,pathlib
from pick import ALL,OKM,SAT,GR
import yurtdisi
def donuk(k):
    """Kural 26 Aralik 2026'da degismeden once kilitlenen maclar oldugu gibi kalir"""
    return 'k' not in k and k['t']<='2026-12-27T17:00'
def hata(i,n,eski=False):
    """eski: kural degismeden once kilitlenmis mac, iddaa satis kurali aranmaz"""
    h=[];t=dict(zip(ALL,OKM));sat=dict(zip(ALL,SAT))
    if not isinstance(n,dict):return ['kayit nesne degil']
    for c in('ana','yed','sur'):
        if n.get(c) not in t:h.append(f'{c}: bilinmeyen kod {n.get(c)}')
        elif c=='ana' and not t[n[c]]:h.append('ana: duz mac sonucu ana tercih olamaz')
        elif not sat[n[c]] and not eski:h.append(f"{c}: {n[c]} iddaa'da tek bahis olarak yok")
    if len({n.get(c) for c in('ana','yed','sur')})<3:h.append('ana, yed, sur ayni olamaz')
    for c,mn,mx in(('ne',60,900),('bo',20,500)):
        if not isinstance(n.get(c),str) or not mn<=len(n[c])<=mx:h.append(f'{c}: {mn}-{mx} karakter metin olmali')
    if not isinstance(n.get('hb',[]),list) or len(n.get('hb',[]))>4 or not all(isinstance(x,str) and len(x)<=200 for x in n.get('hb',[])):h.append('hb: en cok 4 kisa metin')
    ky=n.get('ky',[])
    if not isinstance(ky,list) or not all(isinstance(x,list) and len(x)==2 and all(isinstance(y,str) for y in x) and re.match(r'https://',x[1]) for x in ky):h.append('ky: [ad, https adresi] listesi olmali')
    return h
if __name__=='__main__':
    KOK=pathlib.Path(__file__).resolve().parent.parent;K=KOK/'yorum';rd=lambda p:json.load(open(p,encoding='utf8')) if p.exists() else {}
    y=rd(K/'yorumlar.json');m={x['id']:x for x in rd(K/'maclar.json')};o=rd(K/'oranlar.json');kl=rd(KOK/'site/kilit.json');n=0
    for i,v in y.items():
        eski=i in kl and donuk(kl[i]);e=hata(i,v,eski)
        for q in e:print(i,'->',q);n+=1
        if i in m and not e and not eski:
            tk=dict(zip('ED',m[i].get('takim_korneri_cizgisi',[None,None])))
            for c,s in(('ana','ana_ve_yedek_adaylari'),('yed','ana_ve_yedek_adaylari'),('sur','surpriz_adaylari')):
                r=re.fullmatch(r'K([ED])[UA](\d\.5)',v[c])
                if r and float(r[2])!=tk[r[1]]:print(i,'->',c,v[c],f"iddaa bu takimin kornerini {tk[r[1]]} cizgisinden aciyor");n+=1
                elif v[c] not in {z['kod'] for z in m[i][s]}:print(i,'-> uyari:',c,v[c],'aday listesinde yok')
    for i,v in o.items():
        for q in yurtdisi.hata(i,v):print('oranlar',i,'->',q);n+=1
        if m and i not in m and not i in kl:print('oranlar',i,'-> uyari: bu kimlikte yaklasan mac yok')
    print(len(y),'yorum,',len(o),'mac orani,',n,'hata');sys.exit(n>0)
