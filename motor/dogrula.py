"""yorumlar.json denetimi: python motor/dogrula.py"""
import json,sys,re,pathlib,datetime
from pick import ALL,OKM,SAT,GR
import yurtdisi
TABAN=.64  # yorumlu macta ana tercihin en dusuk olasiligi
def basladi(k):
    """Turkiye saatiyle baslama ani gecti mi: baslayan macin kaydi degismez, denetlenmez"""
    return k['t']<=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=3)).strftime('%Y-%m-%dT%H:%M')
def kadro_hata(n):
    if not isinstance(n,dict) or n.get('durum') not in('gecerli','degisti'):return ["durum: 'gecerli' ya da 'degisti' olmali"]
    return [] if isinstance(n.get('not'),str) and 20<=len(n['not'])<=300 else ['not: 20-300 karakter metin olmali']
def hata(i,n,eski=False):
    """eski: baslamis mac, iddaa satis kurali aranmaz"""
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
        eski=(i in kl and basladi(kl[i])) or (bool(m) and i not in m);e=hata(i,v,eski)
        for q in e:print(i,'->',q);n+=1
        if i in m and not e and not eski:
            tk=dict(zip('ED',m[i].get('takim_korneri_cizgisi',[None,None])))
            L=m[i]['ana_ve_yedek_adaylari'];q=next((z['olasilik'] for z in L if z['kod']==v['ana']),None);en=max([z['olasilik'] for z in L if z['kod']==m[i]['motor_onerisi']['ana']] or [1])
            if q is not None and q<min(TABAN,en-.03)-.005:print(i,'-> ana',v['ana'],f'olasiligi {q}, en az {min(TABAN,en-.03):.2f} olmali');n+=1
            for c,s in(('ana','ana_ve_yedek_adaylari'),('yed','ana_ve_yedek_adaylari'),('sur','surpriz_adaylari')):
                r=re.fullmatch(r'K([ED])[UA](\d\.5)',v[c])
                if r and float(r[2])!=tk[r[1]]:print(i,'->',c,v[c],f"iddaa bu takimin kornerini {tk[r[1]]} cizgisinden aciyor");n+=1
                elif v[c] not in {z['kod'] for z in m[i][s]}:
                    print(i,'->',c if c=='ana' else 'uyari: '+c,v[c],'aday listesinde yok');n+=c=='ana'
    for i,v in o.items():
        for q in yurtdisi.hata(i,v):print('oranlar',i,'->',q);n+=1
        if m and i not in m and not i in kl:print('oranlar',i,'-> uyari: bu kimlikte yaklasan mac yok')
    kd=rd(K/'kadro.json')
    for i,v in kd.items():
        for q in kadro_hata(v):print('kadro',i,'->',q);n+=1
        if i not in y:print('kadro',i,'-> bu macin yorumu yok, once yorumunu yaz');n+=1
    print(len(y),'yorum,',len(o),'mac orani,',n,'hata');sys.exit(n>0)
