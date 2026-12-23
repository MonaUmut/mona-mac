import pandas as pd,numpy as np,json
from feat import VERI
def facts(f):
    r=pd.read_csv(VERI/f'{f}_results.csv');g=pd.read_csv(VERI/f'{f}_goals.csv');p=pd.read_csv(VERI/f'{f}_players.csv')
    PN={'AFC Bournemouth':'Bournemouth','Brighton & Hove Albion':'Brighton','Coventry City':'Coventry','Hull City':'Hull','Ipswich Town':'Ipswich','Leeds United':'Leeds','Manchester City':'Man City','Manchester United':'Man Utd','Newcastle United':'Newcastle','Nottingham Forest':"Nott'm Forest",'Tottenham Hotspur':'Spurs','Amed SFK':'Amedspor','Caykur Rizespor':'Çaykur Rizespor','Erzurum BB':'Erzurumspor','Eyupspor':'Eyüpspor','Fenerbahce':'Fenerbahçe','Gaziantep FK':'Gaziantep','Genclerbirligi':'Gençlerbirligi','Goztepe':'Göztepe','Çorum FK':'Çorum'}
    p['team']=p.team.replace(PN);g['minute']=pd.to_numeric(g.minute.astype(str).str.extract(r'(\d+)')[0]);O={}
    last=r.date.max()
    for t in sorted(set(r.home)|set(r.away)):
        H=r.home==t;m=r[H|(r.away==t)].sort_values('date');h=(m.home==t).values;S=lambda a,b:np.where(h,m[a],m[b]).astype(float)
        gf,ga=S('ft_home','ft_away'),S('ft_away','ft_home');hf,ha=S('ht_home','ht_away'),S('ht_away','ht_home');cf,ca=S('home_corners','away_corners'),S('away_corners','home_corners')
        yf,ya=S('home_yellow','away_yellow')+S('home_red','away_red'),S('away_yellow','home_yellow')+S('away_red','home_red');sf,sa=S('home_shots','away_shots'),S('away_shots','home_shots');tf,ta=S('home_target','away_target'),S('away_target','home_target');po=S('home_possession','away_possession')
        pts=np.where(gf>ga,3,np.where(gf==ga,1,0));o=dict(oy=len(m),puan=int(pts.sum()),gf=int(gf.sum()),ga=int(ga.sum()),ev=dict(o=int(h.sum()),p=int(pts[h].sum()),gf=int(gf[h].sum()),ga=int(ga[h].sum())),dep=dict(o=int((~h).sum()),p=int(pts[~h].sum()),gf=int(gf[~h].sum()),ga=int(ga[~h].sum())))
        o['son6']=[f"{x.date[5:]} {'E' if q else 'D'} {x.away if q else x.home} {int(a)}-{int(b)}" for (_,x),q,a,b in zip(m.tail(6).iterrows(),h[-6:],gf[-6:],ga[-6:])]
        for n_,u,v in(('korner',cf,ca),('kart',yf,ya),('sut',sf,sa),('isabet',tf,ta)):o[n_]=[round(u.mean(),1),round(v.mean(),1)];o[n_+'_'+('ev')]=[round(u[h].mean(),1),round(v[h].mean(),1)];o[n_+'_dep']=[round(u[~h].mean(),1),round(v[~h].mean(),1)];o[n_+'_son6']=[round(u[-6:].mean(),1),round(v[-6:].mean(),1)]
        o['top']=round(np.nanmean(po),0);o['iy']=[int((hf>ha).sum()),int((hf==ha).sum()),int((hf<ha).sum())];o['iygol']=[int(hf.sum()),int(ha.sum())];o['kg']=int(((gf>0)&(ga>0)).sum());o['u25']=int((gf+ga>2.5).sum());o['golsuz']=int((gf==0).sum());o['golyemedi']=int((ga==0).sum())
        f2,a2=gf-hf,ga-ha
        for nm_,w in(('iyonde',hf>ha),('iyberabere',hf==ha),('iygeride',hf<ha)):o[nm_]=dict(n=int(w.sum()),G=int((gf[w]>ga[w]).sum()),B=int((gf[w]==ga[w]).sum()),M=int((gf[w]<ga[w]).sum()),at2=int(f2[w].sum()),ye2=int(a2[w].sum()))
        # ilk gol ve sonrasi
        first=dict(att=0,W=0,D=0,L=0,ekledi=0,yedi=0);conc=dict(yed=0,W=0,D=0,L=0,cevap15=0,cevap=0);nx=[]
        seg=np.zeros((2,6),int)
        for (_,x),q in zip(m.iterrows(),h):
            z=g[(g.date==x.date)&(g.home==x.home)&(g.away==x.away)].sort_values(['score_home','score_away'],key=None)
            z=z.assign(tot=z.score_home+z.score_away).sort_values('tot')
            if not len(z) or len(z)!=x.ft_home+x.ft_away:continue
            pr=(0,0);L=[]
            for _,w in z.iterrows():
                us=(w.score_home>pr[0])==q if w.score_home!=pr[0] else (not q);us=(w.score_home>pr[0]) if q else (w.score_away>pr[1]);L.append((us,w.minute));pr=(w.score_home,w.score_away)
                seg[0 if us else 1,min(int((w.minute-1)//15),5)]+=1
            a_,b_=(x.ft_home,x.ft_away) if q else (x.ft_away,x.ft_home);rs='W' if a_>b_ else 'D' if a_==b_ else 'L'
            if L[0][0]:
                first['att']+=1;first[rs]+=1
                if len(L)>1:first['ekledi' if L[1][0] else 'yedi']+=1
            else:
                conc['yed']+=1;conc[rs]+=1
                if len(L)>1 and L[1][0]:
                    conc['cevap']+=1;conc['cevap15']+=int(L[1][1]-L[0][1]<=15)
        o['ilkgol']=first;o['geride']=conc;o['dilim']=seg.tolist()
        q=p[p.team==t];a=q.groupby('name').agg(m=('date','nunique'),st=('starter','sum'),g=('goals','sum'),a=('assists','sum'),s=('shots','sum'),sot=('sot','sum'),y=('yellow','sum'),r=('red','sum'),fc=('fouls_committed','sum'),fs=('fouls_suffered','sum'))
        o['golcu']=[f'{n} {int(x.g)}g {int(x.a)}a' for n,x in a.sort_values(['g','a'],ascending=False).head(4).iterrows()];o['sari']=[f'{n} {int(x.y)}s' for n,x in a.sort_values('y',ascending=False).head(4).iterrows()]
        ld=m.date.max();l=q[(q.date==ld)];o['son11']=[f'{x["name"]}({x.position})' for _,x in l[l.starter==1].iterrows()];o['sonkirmizi']=[x['name'] for _,x in l[l.red>0].iterrows()]
        s5=q[q.date.isin(sorted(m.date)[-3:])];reg=a[a.st>=a.st.max()*.6].index;o['sonmacyok']=[n for n in reg if n not in set(l.name)]
        O[t]=o
    for i,t in enumerate(sorted(O,key=lambda k:(-O[k]['puan'],-(O[k]['gf']-O[k]['ga']),-O[k]['gf'])),1):O[t]['sira']=i
    return O
