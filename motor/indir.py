"""Acik verileri indirir ve kullanmadan once denetler. Bozuk veri gelirse durur, eski uygulama yayinda kalir."""
import urllib.request,time,sys
from feat import VERI
SHA='25882a58a736daf7ece3781940eac17ae1117a66'  # gecmis arsiv sabit surum
OM='https://raw.githubusercontent.com/oladeeayo/open-matchday/master/data/'
LIG={'E':'ENG_1_premier-league','T':'TUR_1_super-lig','C':'ENG_2_championship'}
def al(u,p,zorunlu=True):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'mona-mac'}),timeout=120) as r:b=r.read()
            if len(b)<40:raise ValueError('bos dosya')
            p.write_bytes(b);return True
        except Exception as e:
            if getattr(e,'code',0)==404 and not zorunlu:p.unlink(missing_ok=True);return False
            hata=e;time.sleep(4*(i+1))
    if zorunlu:sys.exit(f'Indirilemedi: {u} ({hata})')
    p.unlink(missing_ok=True);return False
def hepsi():
    VERI.mkdir(exist_ok=True)
    if not (VERI/'Matches.csv').exists():al(f'https://raw.githubusercontent.com/xgabora/Club-Football-Match-Data-2000-2025/{SHA}/data/Matches.csv',VERI/'Matches.csv')
    for k,d in LIG.items():
        for f in('results','fixtures','goals','players'):al(f'{OM}{d}/{f}_2627.csv',VERI/f'{k}_{f}.csv',f in('results','fixtures'))
    al(f"{OM}{LIG['E']}/odds_markets_2627.csv",VERI/'E_odds_markets.csv',False)
    import pandas as pd
    for k,n,mx in(('E',160,380),('T',144,306),('C',200,552)):
        r=pd.read_csv(VERI/f'{k}_results.csv')
        if not n<=len(r)<=mx+20:sys.exit(f'{k} sonuc sayisi beklenmedik: {len(r)}')
        for c,lo,hi in(('home_corners',3.5,8),('home_yellow',.8,4),('ft_home',.9,2.5)):
            if not lo<=r[c].mean()<=hi:sys.exit(f'{k} {c} ortalamasi beklenmedik: {r[c].mean():.2f}')
        if r.duplicated(['home','away']).any():sys.exit(f'{k} yinelenen mac var')
if __name__=='__main__':hepsi();print('veri tamam')
