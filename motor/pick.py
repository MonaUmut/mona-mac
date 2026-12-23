import pickle,numpy as np,pandas as pd
from markets import GM,CM,GK,CK,YK
lgt=lambda p:np.log(np.clip(p,1e-4,1-1e-4)/(1-np.clip(p,1e-4,1-1e-4)))
ALL=GK+CK+YK;GR=np.array([(GM.get(k) or CM[k])[0] for k in ALL])
BAN={'ms','cs'}  # duz sonuc ana tercih olmaz
OBV={'HD1','HD2','HE1','HE2','HEX','HDX'}  # 0:1 / 1:0 satirlari duz sonucun ikizi
FAM={'gol':'gol','kg':'gol','aralik':'gol','kmb':'kombine','tg':'takım golü','iki':'takım golü','iys':'yarı','y2s':'yarı','iyg':'yarı','y2g':'yarı','iytg':'yarı','y2tg':'yarı','iykg':'yarı','y2kg':'yarı','hyg':'yarı','iyms':'İY/MS','hnd':'handikap','korner':'korner','kornert':'korner','kornerc':'korner','kart':'kart','kartt':'kart','kartc':'kart','ms':'sonuç','cs':'sonuç'}
fam=np.array([FAM[g] for g in GR])
OKM=np.array([g not in BAN and k not in OBV for g,k in zip(GR,ALL)])
