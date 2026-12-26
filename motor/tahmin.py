"""Modelleri kurar, yaklasan maclarin butun pazarlarini hesaplar."""
import warnings;warnings.filterwarnings('ignore')
import json,pathlib,datetime as DT,re
from feat import *;from markets import *;from pick import ALL,OKM,HEP,SAT,IXA,GR,fam,lgt,cizgi,satis;import yurtdisi as YD
from sklearn.ensemble import HistGradientBoostingRegressor as G
sig=lambda z:1/(1+np.exp(-z));KAL=json.load(open(pathlib.Path(__file__).with_name('kalibrasyon.json')));assert KAL['kod']==ALL
HAFTA=3  # her ligde kac hafta ilerisi
def fikstur(simdi):
    R=[]
    for f,dv,m in(('E','E0',EM),('T','T1',TM)):
        q=pd.read_csv(VERI/f'{f}_fixtures.csv').dropna(subset=['date','home','away']);q=q[q.date>=str((simdi-DT.timedelta(days=1)).date())].sort_values(['date','time'])
        r=pd.read_csv(VERI/f'{f}_results.csv');ok=set(zip(r.home,r.away));q=q[[x not in ok for x in zip(q.home,q.away)]]
        gw=list(dict.fromkeys(q.gw))[:HAFTA];q=q[q.gw.isin(gw)]
        R.append(pd.DataFrame({'Division':dv,'MatchDate':pd.to_datetime(q.date),'time':q.time,'gw':q.gw,'HomeTeam':q.home.replace(m),'AwayTeam':q.away.replace(m),'rh':q.home,'ra':q.away}))
    return pd.concat(R,ignore_index=True)
SL={'manchester-united':'Man United','manchester-city':'Man City','newcastle-utd':'Newcastle','nottingham':"Nott'm Forest",'tottenham':'Tottenham','aston-villa':'Aston Villa','hull-city':'Hull','crystal-palace':'Crystal Palace'}
def oranlar():
    p=VERI/'E_odds_markets.csv'
    if not p.exists():return None
    try:
        o=pd.read_csv(p);mk=o.match_id.str.replace(r'^ENG_\d+T\d+_','',regex=True).str.split('_vs_');n=lambda s:SL.get(s,s.replace('-',' ').title())
        o['h'],o['a'],o['sel']=mk.str[0].map(n),mk.str[1].map(n),o.selection.fillna('x')
        return o.groupby(['h','a','market','scope',o.line.fillna(-99),'sel']).agg(od=('odds','median'),n=('odds','size'))
    except Exception as e:print('oran dosyasi okunamadi, oransiz devam:',e);return None
def oran(med,h,a,mk,sc,ln,s,en=2):
    if med is None:return None
    try:r=med.loc[(h,a,mk,sc,ln,s)];return float(r.od) if r.n>=en else None
    except KeyError:return None
O=['pH','pD','pA','po']
def hesapla(simdi,hakem,yd={}):
    d=load();X=fikstur(simdi);med=oranlar()
    if not len(X):raise SystemExit('Yaklasan mac yok, uygulama oldugu gibi kaliyor')
    for c in('OddHome','OddDraw','OddAway','Over25','Under25'):X[c]=np.nan
    for i,r in X.iterrows():
        if r.Division=='E0':
            for c,s in(('OddHome','home'),('OddDraw','draw'),('OddAway','away')):X.loc[i,c]=oran(med,r.HomeTeam,r.AwayTeam,'home_draw_away','full_time',-99,s) or np.nan
            for c,s in(('Over25','over'),('Under25','under')):X.loc[i,c]=oran(med,r.HomeTeam,r.AwayTeam,'over_under','full_time',2.5,s) or np.nan
    L=np.where(X.Division=='E0','E','T');X['id']=[kimlik(l,g,nm_(h),nm_(a)) for l,g,h,a in zip(L,X.gw,X.HomeTeam,X.AwayTeam)];X['L']=L
    for i,r in X.iterrows():  # dosyada mac orani yoksa (Super Lig) yorumcunun topladigi orani kullan
        for c,k in(('OddHome','MS1'),('OddDraw','MSX'),('OddAway','MS2'),('Over25','U2.5'),('Under25','A2.5')):
            if pd.isna(r[c]) and k in yd.get(r.id,{}):X.loc[i,c]=yd[r.id][k]
    D,F=feats(d,X.drop(columns=['time','gw','rh','ra','id','L']));P,po=fair(D);F['pH'],F['pD'],F['pA'],F['po']=P[:,0],P[:,1],P[:,2],po
    Y={'gh':D.FTHome,'ga':D.FTAway,'ch':D.HomeCorners,'ca':D.AwayCorners,'yh':D.HomeYellow+D.HomeRed,'ya':D.AwayYellow+D.AwayRed};Y={k:v.values.astype(float) for k,v in Y.items()}
    nf=len(X);m=(D.MatchDate>='2008-07-01').values&(F.nh>=8).values&(F.na>=8).values&(np.arange(len(D))<len(D)-nf)&np.isfinite(Y['ch'])&np.isfinite(Y['yh'])
    X0=[c for c in F if c not in O];FX=F.iloc[-nf:].reset_index(drop=True);Q={};var=FX.pH.notna().values&FX.po.notna().values
    for nm,C in(('oran',X0+O),('oransiz',X0)):
        for k,y in Y.items():
            if nm=='oran' and k[0]=='g':continue
            u=m&np.isfinite(y)&(F.pH.notna().values if nm=='oran' else True)
            Q[nm,k]=np.mean([G(loss='poisson',learning_rate=.035,max_iter=350,max_leaf_nodes=15,min_samples_leaf=400,l2_regularization=20,random_state=s).fit(F.loc[u,C],y[u]).predict(FX[C]) for s in(0,1)],0)
    X['hk']=[(hakem.get(i) or [''])[0] for i in X.id];rf=np.array([(np.clip(hakem[i][1],3.2,5)/4)**.5 if i in hakem else 1. for i in X.id])
    for nm in('oran','oransiz'):
        for k in('yh','ya'):Q[nm,k]=Q[nm,k]*rf
    ds=KAL['dagilim'];R={};ng,nk=len(GK),len(GK)+len(CK)
    def ikili(tip,u,v,i):
        """Tek macin korner ya da kart olasiliklari: oranli ve oransiz model, kalibrasyon, birlesim"""
        M,b=(MK,slice(ng,nk)) if tip=='c' else (MY,slice(nk,None));o=[]
        for n,(x,y) in(('oranli',u),('oransiz',v)):
            q=pairp(np.array([x]),np.array([y]),*ds[tip],M)[0]
            for g in(np.array(KAL['genel'][n])[b],np.array(KAL['lig'][n+L[i]])[b]):q=sig(g[:,0]+g[:,1]*lgt(q))
            o.append(q)
        return sig((lgt(o[0])+lgt(o[1]))/2) if var[i] else o[1]
    for nm in('oransiz','oran'):
        l,mu=Q['oransiz','gh'].copy(),Q['oransiz','ga'].copy()
        if nm=='oran' and var.any():l[var],mu[var]=solve(FX.loc[var,['pH','pD','pA']].values,FX.po.values[var])
        c=[np.where(var|(nm=='oransiz'),Q[nm,k],Q['oransiz',k]) for k in('ch','ca','yh','ya')]
        p=np.hstack([goalp(l,mu),pairp(c[0],c[1],*ds['c'],MK),pairp(c[2],c[3],*ds['y'],MY)]);n='oranli' if nm=='oran' else 'oransiz'
        g=np.array(KAL['genel'][n]);p=sig(g[:,0]+g[:,1]*lgt(p))
        for t in'ET':
            w=np.array(KAL['lig'][n+t]);p[L==t]=sig(w[:,0]+w[:,1]*lgt(p[L==t]))
        R[nm]=(p,l,mu,c)
    a,b=R['oran'],R['oransiz'];w=np.r_[np.full(len(GK),.8),np.full(len(ALL)-len(GK),.5)];p=np.where(var[:,None],sig(w*lgt(a[0])+(1-w)*lgt(b[0])),b[0])
    X['lh'],X['la']=np.where(var,a[1],b[1]),np.where(var,a[2],b[2])
    for k,u,v in zip(('kh','ka','yh','ya'),a[3],b[3]):X[k]=np.where(var,(u+v)/2,v)
    X['yd']=0
    for i in range(len(X)):  # yurt disi korner ve kart oranlari varsa beklentiyi yari yariya piyasaya cek
        h=YD.paysiz(yd.get(X.id[i],{}))
        for tip,(e_,d_),S,on in(('c',('kh','ka'),slice(ng,nk),CK),('y',('yh','ya'),slice(nk,None),YK)):
            H={k:q for k,q in h.items() if k in on}
            if len(H)<2:continue
            j=0 if tip=='c' else 2;u,v=(a[3][j][i],a[3][j+1][i]),(b[3][j][i],b[3][j+1][i]);f=lambda s,t:ikili(tip,(u[0]*s,u[1]*t),(v[0]*s,v[1]*t),i)
            assert abs(f(1,1)-p[i,S]).max()<1e-4,'korner/kart hesabi tutmuyor'
            s,t=YD.uydur(f,on,H);p[i,S]=f(s,t);X.loc[i,e_]*=s;X.loc[i,d_]*=t;X.loc[i,'yd']=1
    if not np.isfinite(p).all() or p.min()<0 or p.max()>1:raise SystemExit('Olasilik hatasi, yayin durduruldu')
    BR=np.array([KAL['taban'][t] for t in L]);return X,p,BR,med
from ortak import kimlik,nm as nm_
def guven(p,BR,X):
    """Korner ve kartta motor kendine fazla guveniyordu (%65 deyip %60 tutturuyordu): lig ortalamasina dogru cek. Yurt disi orani olan macta yarisi kadar."""
    p=p.copy()
    for f,k in KAL['guven'].items():
        j=np.where(fam==f)[0];kk=np.where(X.yd.values>0,(1+k)/2,k)[:,None];p[:,j]=sig(lgt(BR[:,j])+kk*(lgt(p[:,j])-lgt(BR[:,j])))
    return p
UST=.78
def sec(p,BR,X):
    """Ana ve yedek: en cok tutmasi beklenen, ama her macta tutan seyler degil bu maca ozgu olan. Yalniz iddaa'da satilanlar."""
    lift=lgt(p)-lgt(BR);S=np.array([satis(*c) for c in zip(X.ce,X.cd)]);puan=3*lgt(p)+np.minimum(lift,1);v=OKM&S&HEP&(p<=UST)
    q=np.where(v&(lift>=.15)&(p>=.55),puan,-9);bos=q.max(1)==-9;q[bos]=np.where(v[bos],lgt(p[bos]),-9);m=q.argmax(1);f=fam[m]
    q2=np.where(v&(lift>=.1)&(fam[None,:]!=f[:,None]),puan,-9);y=q2.argmax(1)
    q3=np.where(OKM&S&(p>=.28)&(p<=.42)&np.isin(fam,['İY/MS','kombine','handikap','takım golü','yarı'])&(fam[None,:]!=f[:,None]),lift,-9)
    return m,y,q3.argmax(1),lift,puan,S
