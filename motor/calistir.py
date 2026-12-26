"""Her gun calisir: indir, hesapla, karneyi isle, uygulamanin veri dosyalarini yaz."""
import json,sys,datetime as DT,os
import indir
if '--indirme' not in sys.argv:indir.hepsi()
from tahmin import *;from ortak import *;from facts import facts;from pick import FAM;import dogrula
SITE=KOK/'site';oku=lambda p,v:json.load(open(p,encoding='utf8')) if p.exists() else v
def guvenli(p):
    try:return oku(p,{})
    except ValueError as e:print('dosya okunamadi, oransiz devam:',p.name,e);return {}
def yaz(p,o,**k):
    t=p.with_suffix('.tmp');t.write_text(json.dumps(o,ensure_ascii=False,allow_nan=False,**k),encoding='utf8');os.replace(t,p)
simdi=DT.datetime.now(DT.UTC).replace(tzinfo=None);hakem=oku(KOK/'yorum/hakemler.json',{});yorum=oku(KOK/'yorum/yorumlar.json',{})
hakem={k:v for k,v in hakem.items() if isinstance(v,list) and len(v)==2 and isinstance(v[0],str) and isinstance(v[1],(int,float))}
YDO=YD.oku(guvenli(KOK/'yorum/oranlar.json'));X,P,BR,med=hesapla(simdi,hakem,YDO);A=list(ALL);P=P2=guven(P,BR,X);KAD=guvenli(KOK/'yorum/kadro.json');FC={t:facts(t) for t in'ET'}
v=lambda x:str(round(float(x),1)).replace('.',',');v2=lambda x:f'{float(x):.2f}'.replace('.',',')
def kume(r):
    """Biten macta tutan pazarlar (sutunlar ALL sirasinda)"""
    c=[min(max(int(u),0),K-1) for u in(r.ht_home,r.ht_away,r.ft_home-r.ht_home,r.ft_away-r.ht_away)];n=lambda u:min(int(u),N-1)
    return np.r_[MASK[c[0]*K**3+c[1]*K**2+c[2]*K+c[3]],MK[n(r.home_corners)*N+n(r.away_corners)],MY[n(r.home_yellow+r.home_red)*N+n(r.away_yellow+r.away_red)]]>0
RS={t:pd.read_csv(VERI/f'{t}_results.csv').dropna(subset=['home_corners','away_corners','home_yellow','away_yellow','ht_home','ht_away']).sort_values('date') for t in'ET'}
for t in'ET':
    for c in('home_red','away_red'):RS[t][c]=RS[t][c].fillna(0)
HIT={t:np.array([kume(r) for _,r in RS[t].iterrows()]) for t in'ET'}
def tekrar(L,rh,ra,j):
    a=HIT[L][(RS[L].home==rh).values,j][-8:];b=HIT[L][(RS[L].away==ra).values,j][-8:];return int(a.sum()),len(a),int(b.sum()),len(b)
def auto(k,h,a,H,G_,x):
    g=(GM.get(k) or CM[k])[0];f=FAM[g];a1,n1,b1,n2=tekrar(x.L,x.rh,x.ra,A.index(k))
    s=f"Bu seçenek {h} takımının evindeki son {n1} maçın {a1} tanesinde, {a} takımının son {n2} deplasmanının {b1} tanesinde tuttu."
    if f=='korner':t=f"{h} evinde maç başına {v(H['korner_ev'][0])} korner kullanıp {v(H['korner_ev'][1])} veriyor. {a} dışarıda {v(G_['korner_dep'][0])} kullanıp {v(G_['korner_dep'][1])} veriyor.";b='Erken gelen gol. Öne geçen taraf bastırmayı bırakır, korner dağılımı değişir.'
    elif f=='kart':t=f"{h} evinde maç başına {v(H['kart_ev'][0])}, {a} dışarıda {v(G_['kart_dep'][0])} kart görüyor. Rakipleri de sırasıyla {v(H['kart_ev'][1])} ve {v(G_['kart_dep'][1])}.";b='Hakem. Sakin bir isim atanırsa bu tercih zayıflar.' if not x.hk else 'Maç erken kopar ve tempo düşerse kart da azalır.'
    else:e,d=H['ev'],G_['dep'];t=f"{h} evinde {e['o']} maçta {e['gf']} attı, {e['ga']} yedi. {a} dışarıda {d['o']} maçta {d['gf']} attı, {d['ga']} yedi. Motorun gol beklentisi {v2(x.lh)} - {v2(x.la)}.";b='Erken kırmızı kart ya da beklenmedik bir ilk gol oyunun yönünü değiştirir.'
    return t+' '+s,b
def habit(o):
    g,w=o['iygeride'],o['iyonde'];s=[f"Devreyi önde kapattığı {w['n']} maçtan {w['G']} galibiyet" if w['n'] else 'Hiçbir maçta devreyi önde kapatamadı',f"geride kapattığı {g['n']} maçtan {g['G']} galibiyet, {g['B']} beraberlik çıkardı" if g['n'] else 'hiç devre geride kapatmadı'];i,c=o['ilkgol'],o['geride']
    return ', '.join(s)+'.'+(f" İlk golü attığı {i['att']} maçta sıradaki gol {i['ekledi']} kez yine ondan, {i['yedi']} kez rakipten geldi." if i['att']+c['yed']>=.85*o['oy'] and i['att']>=3 else '')
B={'KGV':('both_teams_to_score','full_time',-99,'yes'),'KGY':('both_teams_to_score','full_time',-99,'no'),'IYKG':('both_teams_to_score','first_half',-99,'yes'),'Y2KG':('both_teams_to_score','second_half',-99,'yes')}
for c,s in(('1','home'),('X','draw'),('2','away')):
    for q,t in(('MS','full_time'),('IY','first_half'),('Y2','second_half')):B[q+c]=('home_draw_away',t,-99,s)
for l in(.5,1.5,2.5,3.5,4.5):
    for c,s in(('U','over'),('A','under')):
        for q,t in(('','full_time'),('IY','first_half'),('Y2','second_half')):B[f'{q}{c}{l}']=('over_under',t,l,s)
for x_ in'1X2':
    for y_ in'1X2':B[f'IM{x_}{y_}']=('half_full_time','full_time',-99,f'{x_}/{y_}'.lower())
def tkc(o,t,v):
    """Takim korneri cizgisi: yurt disinda acilan cizgi (iddaa ile ayni), yoksa beklenen kornerden"""
    c=[(abs(o[k]-1.9),float(k[3:])) for k in o if k[:3] in('K'+t+'U','K'+t+'A')];return min(c)[1] if c else v
OR=[{**{k:round(z,2) for k in A if k in B and (z:=oran(med,x.HomeTeam,x.AwayTeam,*B[k],3))}} for _,x in X.iterrows()]
for i,x in X.iterrows():
    for k,z in YDO.get(x.id,{}).items():
        if k in IXA:OR[i].setdefault(k,round(float(z),2))
cz=[(tkc(YDO.get(x.id,{}),'E',cizgi(x.kh,x.ka)[0]),tkc(YDO.get(x.id,{}),'D',cizgi(x.kh,x.ka)[1])) for _,x in X.iterrows()];X['ce'],X['cd']=[c[0] for c in cz],[c[1] for c in cz]
OD=np.array([[o.get(k,np.nan) for k in A] for o in OR]);mm,yy,ss,lift,puan,SM=sec(P,BR,X)
ORN={k:oku(KOK/'motor/iddaa.json',{})[k] for k in('yd','pay')}  # olculen iddaa orani: yurt disina ve olasiliga gore
def norm(i,j):
    """iddaa'nin normalde verecegi oran: yurt disi oraninin payi, yoksa olasiliktan"""
    f=FAM[GR[j]];return max(1.01,float(OD[i,j]*ORN['yd'][f] if np.isfinite(OD[i,j]) else ORN['pay'][f]/P2[i,j]))
kilit=oku(SITE/'kilit.json',{});M=[];bilgi=[]
for i,x in X.iterrows():
    h,a=nm(x.HomeTeam),nm(x.AwayTeam);H,G_=FC[x.L][x.rh],FC[x.L][x.ra];tm=x.time if isinstance(x.time,str) else '20:00'
    dt=pd.Timestamp(f'{x.MatchDate.date()} {tm}',tz='Europe/Paris').tz_convert('Europe/Istanbul').tz_localize(None);kala=(dt-pd.Timedelta(hours=3)-pd.Timestamp(simdi)).total_seconds()/3600
    n=yorum.get(x.id);don=x.id in kilit and kala<=0;ht=dogrula.hata(x.id,n,don) if n else ['yok'];n=None if ht else n
    if n and not don and not(all(.1<=P[i,A.index(n[c])]<=.9 for c in('ana','yed','sur')) and SM[i,A.index(n['ana'])] and P[i,A.index(n['ana'])]>=min(dogrula.TABAN,P[i,mm[i]]-.03)):n=None
    if don:ana,yed,sur=[kilit[x.id][c] for c in('ana','yed','sur')]
    elif n:ana,yed,sur=n['ana'],n['yed'],n['sur']
    else:ana,yed,sur=A[mm[i]],A[yy[i]],A[ss[i]]
    if n and n['ana']==ana:ne,bo,hb,ky=n['ne'],n['bo'],n.get('hb',[]),n.get('ky',[])
    else:(ne,bo),hb,ky=auto(ana,h,a,H,G_,x),[],[]
    team=lambda o:dict(sira=o['sira'],puan=o['puan'],son=[r.split()[-1] for r in o['son6']][-5:],hal=habit(o),gol=o['golcu'][:3]);p=lambda k:P[i,A.index(k)]
    od=OR[i];nid={k:round(norm(i,A.index(k)),2) for k in(ana,yed,sur)}
    M.append(dict(id=x.id,lig=x.L,hf=int(x.gw),t=dt.strftime('%Y-%m-%dT%H:%M'),e=h,d=a,hk=x.hk or None,b=[round(float(u),2) for u in(x.lh,x.la,x.kh,x.ka,x.yh,x.ya)],p=[int(round(1000*u)) for u in P2[i]],ana=ana,yed=yed,sur=sur,ne=ne,bo=bo,hb=hb,ky=ky,te=team(H),td=team(G_),o=od,c=[float(x.ce),float(x.cd)],kd=[kd['durum'],kd['not']] if (kd:=KAD.get(x.id)) and not dogrula.kadro_hata(kd) and n else None))
    if 0<kala<=30 and not don:kilit[x.id]=dict(k=3,m=f'{h} - {a}',ad=name(ana,h,a),t=dt.strftime('%Y-%m-%dT%H:%M'),ana=ana,yed=yed,sur=sur,p=[round(float(P2[i,A.index(k)]),3) for k in(ana,yed,sur)],o=[od.get(k) for k in(ana,yed,sur)],i=[nid[k] for k in(ana,yed,sur)],z=simdi.strftime('%Y-%m-%dT%H:%MZ'))
    es=np.where(OKM&SM[i],puan[i],-9);c1=[j for j in np.argsort(-np.where(HEP,es,-9)) if .55<=P[i,j]<=.82 and es[j]>-9 and HEP[j] and lift[i,j]>=.1][:18];c2=[j for j in np.argsort(-lift[i]) if .28<=P[i,j]<=.42 and es[j]>-9][:10];w=lambda js:[dict(kod=A[j],ad=name(A[j],h,a),olasilik=round(float(P2[i,j]),2),lig_ortalamasi=round(float(BR[i,j]),2),iddaa_normali=round(norm(i,j),2),ev_ve_deplasman_tekrari='%d/%d ev, %d/%d deplasman'%tekrar(x.L,x.rh,x.ra,j)) for j in js]
    bilgi.append(dict(id=x.id,mac=f'{h} - {a}',saat_tr=dt.strftime('%Y-%m-%d %H:%M'),hakem=x.hk or None,yorum_var=bool(n),oran_var=bool(YDO.get(x.id)),takim_korneri_cizgisi=[float(x.ce),float(x.cd)],beklenen=dict(gol=[round(x.lh,2),round(x.la,2)],korner=[round(x.kh,1),round(x.ka,1)],kart=[round(x.yh,1),round(x.ya,1)]),motor_onerisi=dict(ana=A[mm[i]],yed=A[yy[i]],sur=A[ss[i]]),ana_ve_yedek_adaylari=w(c1),surpriz_adaylari=w(c2),ev=H,deplasman=G_))
sonuc=oku(SITE/'sonuc.json',{})
for t in'ET':
    ad=TM if t=='T' else EM
    for (_,r),hz in zip(RS[t].iterrows(),HIT[t]):
        k=kimlik(t,r.gw,nm(ad.get(r.home,r.home)),nm(ad.get(r.away,r.away)))
        if k in kilit:sonuc[k]=[A[j] for j in np.flatnonzero(hz)]
KF=[(k,(GM.get(k) or CM[k])[1],FAM[(GM.get(k) or CM[k])[0]],int(OKM[j]),int(SAT[j])) for j,k in enumerate(A)]
out=dict(gun=str(max(RS[t].date.max() for t in'ET')),kod=KF,taban={t:[int(round(1000*u)) for u in KAL['taban'][t]] for t in'ET'},karne=oku(KOK/'motor/karne.json',{}),oran=ORN,mac=M)
c=dict(separators=(',',':'));yaz(SITE/'veri.json',out,**c);yaz(SITE/'kilit.json',kilit,indent=0);yaz(SITE/'sonuc.json',sonuc,**c)
yaz(KOK/'yorum/maclar.json',bilgi,indent=1,default=lambda z:z.item() if hasattr(z,'item') else str(z))
print(f'{len(M)} mac, {sum(b["yorum_var"] for b in bilgi)} yorumlu, {sum(bool(YDO.get(x)) for x in X.id)} yurt disi oranli, {len(kilit)} kilitli, {len(sonuc)} sonuclu, veri {out["gun"]}')
