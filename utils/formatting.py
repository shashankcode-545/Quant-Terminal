import math


def _mc(v):
    if v is None: return "N/A"
    try:
        v = float(v)
        if v >= 1e12: return f"${v/1e12:.2f}T"
        if v >= 1e9:  return f"${v/1e9:.2f}B"
        if v >= 1e6:  return f"${v/1e6:.2f}M"
        return f"${v:,.0f}"
    except: return "N/A"

def _dy(v):
    if v is None: return "N/A"
    try: return f"{float(v)*100:.2f}%"
    except: return "N/A"

def _vol(v):
    if v is None: return "N/A"
    try:
        v = float(v)
        if v >= 1e9:  return f"{v/1e9:.2f}B"
        if v >= 1e6:  return f"{v/1e6:.2f}M"
        if v >= 1e3:  return f"{v/1e3:.2f}K"
        return f"{v:,.0f}"
    except: return "N/A"

def _sf(v, fmt="{:.2f}"):
    if v is None or (isinstance(v, float) and math.isnan(v)): return "N/A"
    try: return fmt.format(float(v))
    except: return str(v)

def _usd(v):
    return _sf(v, "${:.2f}")

def _pct(v):
    if v is None or (isinstance(v, float) and math.isnan(v)): return "N/A"
    try: return f"{float(v)*100:.2f}%"
    except: return "N/A"

def _cls(v):
    return "up" if (v is not None and v >= 0) else "dn"

def _arrow(v):
    if v is None: return ""
    return "▲" if v >= 0 else "▼"

def _sign(v):
    if v is None: return ""
    return "+" if v >= 0 else ""


