"""Tek dagilimdan butun pazarlar. Gol: 4 boyutlu (IY ev, IY dep, 2Y ev, 2Y dep). Korner/kart: iliskili NB."""
import numpy as np
from scipy.special import gammaln
from scipy.stats import nbinom
K=7;h1,a1,h2,a2=[x.ravel() for x in np.indices((K,)*4)];H,A=h1+h2,a1+a2;T=H+A;T1=h1+a1;T2=h2+a2
sg=lambda x,y:np.where(x>y,0,np.where(x==y,1,2));R1,R,R2=sg(h1,a1),sg(H,A),sg(h2,a2)
KG=(H>0)&(A>0)
GM={}  # kod: (grup, ad, maske) ; {E}=ev {D}=dep
def add(k,g,n,m):GM[k]=(g,n,m)
for c,i in(('1',0),('X',1),('2',2)):add('MS'+c,'ms','Maç sonucu '+c,R==i);add('IY'+c,'iys','İlk yarı sonucu '+c,R1==i);add('Y2'+c,'y2s','İkinci yarı sonucu '+c,R2==i)
add('CS1X','cs','Çifte şans 1-X',R<2);add('CSX2','cs','Çifte şans X-2',R>0);add('CS12','cs','Çifte şans 1-2',R!=1)
add('KGV','kg','Karşılıklı gol var',KG);add('KGY','kg','Karşılıklı gol yok',~KG)
f=lambda l:str(l).replace('.',',')
for l in(1.5,2.5,3.5,4.5):add(f'U{l}','gol',f'{f(l)} gol üstü',T>l);add(f'A{l}','gol',f'{f(l)} gol altı',T<l)
for l in(.5,1.5,2.5):
    u_,a_=(' gol atar',' gol atamaz') if l==.5 else (f' {f(l)} gol üstü',f' {f(l)} gol altı');add(f'EU{l}','tg','{E}'+u_,H>l);add(f'EA{l}','tg','{E}'+a_,H<l);add(f'DU{l}','tg','{D}'+u_,A>l);add(f'DA{l}','tg','{D}'+a_,A<l)
for l in(.5,1.5):add(f'IYU{l}','iyg',f'İlk yarı {f(l)} gol üstü',T1>l);add(f'IYA{l}','iyg',f'İlk yarı {f(l)} gol altı',T1<l)
for l in(.5,1.5,2.5):add(f'Y2U{l}','y2g',f'İkinci yarı {f(l)} gol üstü',T2>l);add(f'Y2A{l}','y2g',f'İkinci yarı {f(l)} gol altı',T2<l)
add('IYEU','iytg','{E} ilk yarıda gol atar',h1>0);add('IYEY','iytg','{E} ilk yarıda gol atamaz',h1==0);add('IYDU','iytg','{D} ilk yarıda gol atar',a1>0);add('IYDY','iytg','{D} ilk yarıda gol atamaz',a1==0)
add('Y2EU','y2tg','{E} ikinci yarıda gol atar',h2>0);add('Y2DU','y2tg','{D} ikinci yarıda gol atar',a2>0)
add('IYKG','iykg','İlk yarı karşılıklı gol var',(h1>0)&(a1>0));add('Y2KG','y2kg','İkinci yarı karşılıklı gol var',(h2>0)&(a2>0))
add('YG1','hyg','İlk yarıda daha çok gol',T1>T2);add('YG2','hyg','İkinci yarıda daha çok gol',T2>T1);add('YGX','hyg','Yarılarda eşit gol',T1==T2)
for i,x in enumerate('1X2'):
    for j,y in enumerate('1X2'):add(f'IM{x}{y}','iyms',f'İY/MS {x}/{y}',(R1==i)&(R==j))
for c,i in(('1',0),('X',1),('2',2)):add('HE'+c,'hnd',f'Handikap 0:1 sonuç {c}',sg(H-1,A)==i);add('HD'+c,'hnd',f'Handikap 1:0 sonuç {c}',sg(H+1,A)==i)
for c,m in(('1',R==0),('2',R==2),('1X',R<2),('X2',R>0)):
    q={'1':'Ev kazanır','2':'Deplasman kazanır','1X':'1-X','X2':'X-2'}[c]
    add(f'{c}&U1.5','kmb',f'{q} ve 1,5 üst',m&(T>1.5));add(f'{c}&U2.5','kmb',f'{q} ve 2,5 üst',m&(T>2.5));add(f'{c}&A3.5','kmb',f'{q} ve 3,5 alt',m&(T<3.5));add(f'{c}&KG','kmb',f'{q} ve karşılıklı gol',m&KG)
add('G23','aralik','Toplam gol 2-3',(T>1)&(T<4));add('E2Y','iki','{E} iki yarıda da gol atar',(h1>0)&(h2>0));add('D2Y','iki','{D} iki yarıda da gol atar',(a1>0)&(a2>0))
add('G2Y','iki','İki yarıda da gol olur',(T1>0)&(T2>0))
for c,t,i in(('E','{E}',0),('D','{D}',2)):add(c+'YK','yk',t+' en az bir yarıyı kazanır',(R1==i)|(R2==i))
add('I2A','i2a','İki yarıda da 1,5 gol altı',(T1<2)&(T2<2))
GK=list(GM);MASK=np.array([GM[k][2] for k in GK]).T.astype(np.float32)
SH=(.4405,.4365);MH=np.array([1.146,1.081,.975,.964,.987]);MA=np.array([1.033,.976,.952,1.062,1.106])
lg=gammaln(np.arange(K)+1);po=lambda l:np.exp(-l[...,None]+np.log(l[...,None])*np.arange(K)-lg)
di,dj=np.indices((K,K));DF=np.clip(di-dj,-2,2)+2
def joint(l,m,sh=SH,mh=MH,ma=MA):
    n=len(l);P1=po(l*sh[0])[:,:,None]*po(m*sh[1])[:,None,:]
    a=po((l*(1-sh[0]))[:,None]*mh);b=po((m*(1-sh[1]))[:,None]*ma)  # n,5,K
    P2=(a[...,None]*b[:,:,None,:])[:,DF]  # n,K,K,K,K
    J=(P1[...,None,None]*P2).reshape(n,-1);return J/J.sum(1,keepdims=True)
def goalp(l,m,ch=1500):return np.concatenate([joint(l[i:i+ch],m[i:i+ch]).astype(np.float32)@MASK for i in range(0,len(l),ch)])
def solve(P,po25):
    """1X2+2,5 ust olasiligindan gol beklentisi"""
    from scipy.spatial import cKDTree
    global _t
    if '_t' not in globals():
        t,s=np.meshgrid(np.linspace(1,6,160),np.linspace(-4,4,260),indexing='ij');u=np.maximum((t+s)/2,.08).ravel();v=np.maximum((t-s)/2,.08).ravel()
        g=goalp(u,v);ix=[GK.index(k) for k in('MS1','MS2','U2.5')];_t=(cKDTree(np.c_[g[:,ix[0]]-g[:,ix[1]],g[:,ix[2]]]),u,v)
    _,i=_t[0].query(np.c_[P[:,0]-P[:,2],po25]);return _t[1][i],_t[2][i]
# korner / kart
N=24;x,y=[z.ravel() for z in np.indices((N,N))]
CM={}
def addc(p,g,nm,ls,le,ld):
    for l in ls:CM[f'{p}U{l}']=(g,f'{f(l)} {nm} üstü',x+y>l);CM[f'{p}A{l}']=(g,f'{f(l)} {nm} altı',x+y<l)
    for l in le:CM[f'{p}EU{l}']=(g+'t',f'{{E}} {f(l)} {nm} üstü',x>l);CM[f'{p}EA{l}']=(g+'t',f'{{E}} {f(l)} {nm} altı',x<l)
    for l in ld:CM[f'{p}DU{l}']=(g+'t',f'{{D}} {f(l)} {nm} üstü',y>l);CM[f'{p}DA{l}']=(g+'t',f'{{D}} {f(l)} {nm} altı',y<l)
    CM[p+'1']=(g+'c',f'En çok {nm}: {{E}}',x>y);CM[p+'2']=(g+'c',f'En çok {nm}: {{D}}',x<y)
addc('K','korner','korner',(7.5,8.5,9.5,10.5,11.5),(3.5,4.5,5.5,6.5),(2.5,3.5,4.5,5.5,6.5));addc('C','kart','kart',(2.5,3.5,4.5,5.5),(.5,1.5,2.5),(.5,1.5,2.5))
CK=[k for k in CM if k[0]=='K'];YK=[k for k in CM if k[0]=='C'];MK=np.array([CM[k][2] for k in CK]).T.astype(np.float32);MY=np.array([CM[k][2] for k in YK]).T.astype(np.float32)
def nb(m,phi):
    if phi<=1.001:
        from scipy.stats import poisson;return poisson.pmf(np.arange(N),m[:,None])
    r=m/(phi-1);return nbinom.pmf(np.arange(N),r[:,None],1/phi)
def pairp(m1,m2,phi1,phi2,rho,M,ch=4000):
    o=[]
    for i in range(0,len(m1),ch):
        u,v=m1[i:i+ch],m2[i:i+ch];p=nb(u,phi1)[:,:,None]*nb(v,phi2)[:,None,:];g=np.arange(N)
        z1=(g-u[:,None])/np.sqrt(phi1*u)[:,None];z2=(g-v[:,None])/np.sqrt(phi2*v)[:,None]
        p=p*np.exp(np.clip(rho*z1[:,:,None]*z2[:,None,:],-3,3));p/=p.sum((1,2),keepdims=True);o.append(p.reshape(len(u),-1).astype(np.float32)@M)
    return np.concatenate(o)
