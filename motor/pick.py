"""Hangi pazar ana tercih olabilir, hangisi iddaa'da satiliyor (26 Aralik 2026 bulteninden)."""
import numpy as np
from markets import GM,CM,GK,CK,YK
lgt=lambda p:np.log(np.clip(p,1e-4,1-1e-4)/(1-np.clip(p,1e-4,1-1e-4)))
ALL=GK+CK+YK;IXA={k:i for i,k in enumerate(ALL)};GR=np.array([(GM.get(k) or CM[k])[0] for k in ALL])
BAN={'ms','cs'}  # duz sonuc ana tercih olmaz
OBV={'HD1','HD2','HE1','HE2','HEX','HDX'}  # 0:1 / 1:0 satirlari duz sonucun ikizi
FAM={'gol':'gol','kg':'gol','aralik':'gol','kmb':'kombine','tg':'takım golü','iki':'takım golü','iys':'yarı','y2s':'yarı','iyg':'yarı','y2g':'yarı','iytg':'yarı','y2tg':'yarı','iykg':'yarı','y2kg':'yarı','hyg':'yarı','yk':'yarı','i2a':'yarı','iyms':'İY/MS','hnd':'handikap','korner':'korner','kornert':'korner','kornerc':'korner','kart':'kart','kartt':'kart','kartc':'kart','ms':'sonuç','cs':'sonuç'}
fam=np.array([FAM[g] for g in GR])
OKM=np.array([g not in BAN and k not in OBV for g,k in zip(GR,ALL)])
# iddaa'da tek bahis olarak bulunmayanlar: cifte sansli kombineler, ikinci yari gol sayisi, takim karti
YOK=lambda g,k:g in{'y2g','y2tg','kartt'} or k[:3] in{'1X&','X2&'} or k=='G2Y'
SAT=np.array([not YOK(g,k) for g,k in zip(GR,ALL)])
# her macta acilmayan cizgiler: gosterilir, ana ve yedek tercihe girmez
HEP=np.array([k not in{'CU2.5','CA2.5','CU5.5','CA5.5','KU7.5','KA7.5'} for k in ALL])
def cizgi(e,d):
    """iddaa takim kornerinde tek cizgi acar. Yurt disi cizgisi yoksa beklenen kornerden (18 cizginin 17'si tuttu)."""
    f=lambda x:float(np.floor(x-.15)+.5);return min(max(f(e),3.5),6.5),min(max(f(d),2.5),6.5)
def satis(ce,cd):
    """Bu macta iddaa'da olan pazarlar"""
    s=SAT.copy()
    for i,k in enumerate(ALL):
        if GR[i]=='kornert':s[i]=float(k[3:])==(ce if k[1]=='E' else cd)
    return s
