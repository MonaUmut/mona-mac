"""Tum maclari tek tabloya koyar, mac oncesi takim gucu (zaman sirali) cikarir."""
import pandas as pd,numpy as np,pathlib
KOK=pathlib.Path(__file__).resolve().parent.parent;VERI=KOK/'veri'
EM={'Man Utd':'Man United','Spurs':'Tottenham','Sheffield Utd':'Sheffield United','Sheffield Wednesday':'Sheffield Weds'}
TM={'Besiktas':'Besiktas','Eyüpspor':'Eyupspor','Fenerbahçe':'Fenerbahce','Gençlerbirligi':'Genclerbirligi','Göztepe':'Goztep','Istanbul Basaksehir':'Buyuksehyr','Çaykur Rizespor':'Rizespor','Çorum':'Corum','Erzurumspor':'Erzurumspor'}
S=['g','s','t','c','y','f','h']  # gol, sut, isabetli sut, korner, kart, faul, ilk yari gol
def load():
    d=pd.read_csv(VERI/'Matches.csv',low_memory=False);d['MatchDate']=pd.to_datetime(d.MatchDate,errors='coerce')
    d=d.dropna(subset=['MatchDate','FTHome','FTAway']);d=d[~(d.Division.isin(['E0','E1','T1'])&(d.MatchDate>='2026-08-01'))]
    R=[]
    for f,dv in(('E','E0'),('C','E1'),('T','T1')):
        r=pd.read_csv(VERI/f'{f}_results.csv');m=TM if f=='T' else EM
        q=pd.DataFrame({'Division':dv,'MatchDate':pd.to_datetime(r.date),'HomeTeam':r.home.replace(m),'AwayTeam':r.away.replace(m),'FTHome':r.ft_home,'FTAway':r.ft_away,'HTHome':r.ht_home,'HTAway':r.ht_away})
        for a,b in(('Shots','shots'),('Target','target'),('Fouls','fouls'),('Corners','corners'),('Yellow','yellow'),('Red','red')):
            q['Home'+a],q['Away'+a]=r['home_'+b],r['away_'+b]
        R.append(q)
    d=pd.concat([d]+R,ignore_index=True)
    for c in('HomeTeam','AwayTeam'):d[c]=d[c].replace({'Nottm Forest':"Nott'm Forest",'Erzurum BB':'Erzurumspor'})
    return d.sort_values('MatchDate',kind='stable').reset_index(drop=True)
def feats(d,fix=None,al=.075):
    """fix: gelecek maclar (sonuc yok) sona eklenir"""
    if fix is not None:d=pd.concat([d,fix],ignore_index=True)
    g=lambda c:d[c].values.astype(float)
    H={'g':g('FTHome'),'s':g('HomeShots'),'t':g('HomeTarget'),'c':g('HomeCorners'),'y':g('HomeYellow')+g('HomeRed'),'f':g('HomeFouls'),'h':g('HTHome')}
    A={'g':g('FTAway'),'s':g('AwayShots'),'t':g('AwayTarget'),'c':g('AwayCorners'),'y':g('AwayYellow')+g('AwayRed'),'f':g('AwayFouls'),'h':g('HTAway')}
    H=np.array([H[k] for k in S]).T;A=np.array([A[k] for k in S]).T;n=len(d);k=len(S)
    base=np.array([[1.5,1.2],[13,11],[4.7,3.9],[5.4,4.5],[1.7,2.0],[12,12.5],[.67,.52]])
    L={};T={};E={};N={};out=np.full((n,4*k+2*k+4),np.nan)
    dv=d.Division.values;ht=d.HomeTeam.values;at=d.AwayTeam.values
    for i in range(n):
        l=L.setdefault(dv[i],base.copy());cc=dv[i][:2] if dv[i][0]!='E' else 'E';h,a=(cc.rstrip('012C'),ht[i]),(cc.rstrip('012C'),at[i])
        th=T.setdefault(h,np.ones((k,2)));ta=T.setdefault(a,np.ones((k,2)));eh,ea=E.get(h,1500.),E.get(a,1500.)
        out[i]=np.r_[th[:,0],th[:,1],ta[:,0],ta[:,1],l[:,0],l[:,1],eh-ea,eh+ea-3000,min(N.get(h,0),60),min(N.get(a,0),60)]
        x,y=H[i],A[i]
        if np.isnan(x[0]):continue
        ok=~np.isnan(x)&~np.isnan(y)
        rx=np.where(ok,x/l[:,0],1);ry=np.where(ok,y/l[:,1],1)
        # rakibin gucune gore duzelt
        ax=rx/np.clip(ta[:,1],.6,1.6);ay=ry/np.clip(th[:,1],.6,1.6);bx=rx/np.clip(th[:,0],.6,1.6);by=ry/np.clip(ta[:,0],.6,1.6)
        w=np.where(ok,al,0)
        th[:,0]+=w*(ax-th[:,0]);ta[:,1]+=w*(bx-ta[:,1]);ta[:,0]+=w*(ay-ta[:,0]);th[:,1]+=w*(by-th[:,1])
        l[:,0]+=np.where(ok,.004,0)*(np.nan_to_num(x)-l[:,0]);l[:,1]+=np.where(ok,.004,0)*(np.nan_to_num(y)-l[:,1])
        r=(x[0]>y[0])+.5*(x[0]==y[0]);e=1/(1+10**(-(eh-ea+65)/400));q=20*(1+.5*max(abs(x[0]-y[0])-1,0))*(r-e);E[h]=eh+q;E[a]=ea-q
        N[h]=N.get(h,0)+1;N[a]=N.get(a,0)+1
    c=[f'{w}{p}_{s}' for w in 'HA' for p in('att','def') for s in S]+[f'L{w}_{s}' for w in 'ha' for s in S]+['elo','elos','nh','na']
    return d,pd.DataFrame(out,columns=c)
def fair(d):
    o=1/d[['OddHome','OddDraw','OddAway']].astype(float).values;P=np.full(o.shape,np.nan)
    ok=np.isfinite(o).all(1)&(o.sum(1)>1)&(o.max(1)<1);lo,hi=np.full(ok.sum(),.8),np.full(ok.sum(),2.);x=o[ok]
    for _ in range(40):
        m=(lo+hi)/2;s=(x**m[:,None]).sum(1);lo=np.where(s>1,m,lo);hi=np.where(s>1,hi,m)
    P[ok]=x**lo[:,None];P[ok]/=P[ok].sum(1,keepdims=True)
    a,b=1/d.Over25.astype(float).values,1/d.Under25.astype(float).values;po=np.where((a+b>1)&(a<1)&(b<1),a/(a+b),np.nan)
    return P,po
