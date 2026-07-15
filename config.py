TICKER_DEFAULT = "AAPL"

INDICES = {
    "S&P 500":    "^GSPC",
    "NASDAQ":     "^IXIC",
    "Dow Jones":  "^DJI",
    "Russell 2K": "^RUT",
    "NIFTY 50":   "^NSEI",
    "BANKNIFTY":  "^NSEBANK",
    "Sensex":     "^BSESN",
    "India VIX":  "^INDIAVIX",
}

SECTORS = [
    "Technology", "Financials", "Healthcare", "Consumer",
    "Energy", "Industrials", "Communication", "Materials",
]

TICKER_GLANCE = {
    "S&P 500": "^GSPC", "NASDAQ": "^IXIC", "Dow Jones": "^DJI",
    "Russell 2K": "^RUT", "VIX": "^VIX",
    "NIFTY 50": "^NSEI", "BANKNIFTY": "^NSEBANK", "Sensex": "^BSESN",
    "Gold": "GC=F", "Silver": "SI=F", "Brent": "BZ=F", "Crude": "CL=F",
    "Bitcoin": "BTC-USD", "Ethereum": "ETH-USD",
    "US Dollar": "DX-Y.NYB", "10Y Yield": "^TNX",
}

WATCHLIST = [
    "AAPL","MSFT","GOOGL","AMZN","META","NVDA","AMD",
    "JPM","GS","BAC","V","MA","WFC",
    "JNJ","PFE","UNH","ABBV","MRK",
    "WMT","TSLA","HD","MCD","NKE","SBUX","KO","PEP","COST",
    "XOM","CVX","COP",
    "GE","CAT","BA","MMM","HON",
    "DIS","PYPL","UBER","PLTR","NFLX","ADBE","CRM","IBM",
    "AVGO","TMO","LIN","QCOM","TXN","SPGI","BLK","SCHW",
    "INTC","CSCO","ORCL","AMAT","MU",
]

POPULAR_TICKERS = ["AAPL","MSFT","GOOGL","AMZN","NVDA","TSLA","META","JPM","V","SPY","QQQ","IWM"]

SECTOR_MAP = {
    "AAPL":"Technology","MSFT":"Technology","NVDA":"Technology","AMD":"Technology",
    "INTC":"Technology","CSCO":"Technology","ORCL":"Technology","AMAT":"Technology",
    "MU":"Technology","QCOM":"Technology","ADBE":"Technology","CRM":"Technology",
    "IBM":"Technology","AVGO":"Technology","TXN":"Technology",
    "JPM":"Financials","GS":"Financials","BAC":"Financials","V":"Financials",
    "MA":"Financials","WFC":"Financials","SPGI":"Financials","BLK":"Financials",
    "SCHW":"Financials","PYPL":"Financials",
    "JNJ":"Healthcare","PFE":"Healthcare","UNH":"Healthcare","ABBV":"Healthcare",
    "MRK":"Healthcare","TMO":"Healthcare",
    "WMT":"Consumer","TSLA":"Consumer","HD":"Consumer","MCD":"Consumer",
    "NKE":"Consumer","SBUX":"Consumer","KO":"Consumer","PEP":"Consumer",
    "COST":"Consumer","AMZN":"Consumer","DIS":"Consumer",
    "XOM":"Energy","CVX":"Energy","COP":"Energy",
    "GE":"Industrials","CAT":"Industrials","BA":"Industrials","MMM":"Industrials",
    "HON":"Industrials",
    "META":"Communication","GOOGL":"Communication","NFLX":"Communication",
    "LIN":"Materials",
    "PLTR":"Technology","UBER":"Industrials",
}

MARKET_INTEL = {
    "VIX":      "^VIX",
    "US Dollar":"DX-Y.NYB",
    "Gold":     "GC=F",
    "Silver":   "SI=F",
    "Crude Oil":"CL=F",
    "Nat Gas":  "NG=F",
    "Bitcoin":  "BTC-USD",
    "Ethereum": "ETH-USD",
    "10Y Yield":"^TNX",
}

CHART_PERIODS = ["1mo", "3mo", "6mo", "ytd", "1y", "2y", "5y", "max"]
CHART_PERIOD_LABELS = {"1mo":"1M","3mo":"3M","6mo":"6M","ytd":"YTD","1y":"1Y","2y":"2Y","5y":"5Y","max":"All"}

REGIONS = {
    "Global": list(INDICES.keys()),
    "US": ["S&P 500","NASDAQ","Dow Jones","Russell 2K"],
    "India": ["NIFTY 50","BANKNIFTY","Sensex","India VIX"],
}

NAV_ITEMS = [
    ("📊", "Dashboard"),
    ("📈", "Markets"),
    ("📋", "Watchlist"),
    ("💼", "Portfolio"),
    ("🔬", "Analysis"),
    ("🔍", "Screeners"),
    ("⚙️", "Settings"),
    ("ℹ️", "About"),
]
