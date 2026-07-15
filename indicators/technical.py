import pandas as pd


def _rsi(s, p=14):
    d = s.diff(); g = d.where(d>0,0).rolling(p).mean(); l = (-d.where(d<0,0)).rolling(p).mean()
    rs = g/l; return 100 - 100/(1+rs)

def _macd(s, f=12, sl=26, sg=9):
    ef = s.ewm(span=f).mean(); es = s.ewm(span=sl).mean(); m = ef - es
    return m, m.ewm(span=sg).mean(), m - m.ewm(span=sg).mean()

def _atr(h, l, c, p=14):
    tr = pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1)
    return tr.rolling(p).mean()

def _adx(h, l, c, p=14):
    pdm = h.diff().clip(lower=0); mdm = (-l.diff()).clip(lower=0)
    tr = pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1)
    atr = tr.rolling(p).mean()
    pdi = 100*(pdm.rolling(p).mean()/atr); mdi = 100*(mdm.rolling(p).mean()/atr)
    dx = 100*((pdi-mdi).abs()/(pdi+mdi))
    return dx.rolling(p).mean(), pdi, mdi

def _bb(s, p=20, std=2):
    ma = s.rolling(p).mean(); sd = s.rolling(p).std()
    return ma+std*sd, ma, ma-std*sd
