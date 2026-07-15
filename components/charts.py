import plotly.graph_objects as go
from plotly.subplots import make_subplots

from indicators.technical import _bb


COMPARISON_COLORS = ['#FF6B6B', '#4ECDC4', '#FFD93D', '#6C5CE7', '#A8E6CF',
                     '#FF8A5C', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']


def sparkline(data, color='#4FC3F7', h=28):
    if data is None or len(data) == 0: return None
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=list(data), mode='lines',
        line=dict(color=color, width=1.1), showlegend=False, hoverinfo='skip'))
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=0, r=0, t=0, b=0), height=h,
        xaxis=dict(visible=False, fixedrange=True),
        yaxis=dict(visible=False, fixedrange=True), showlegend=False)
    return fig


def chart(hist, comparison_data=None):
    if hist.empty:
        fig = go.Figure()
        fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          height=440, xaxis=dict(visible=False), yaxis=dict(visible=False),
                          annotations=[{"text":"No data","x":0.5,"y":0.5,"xref":"paper","yref":"paper",
                                        "showarrow":False,"font":{"color":"rgba(255,255,255,0.15)","size":12}}])
        return fig

    df = hist.copy()
    df['MA20'] = df['Close'].rolling(20).mean()
    df['MA50'] = df['Close'].rolling(50).mean()
    df['MA200'] = df['Close'].rolling(200).mean()
    df['EMA9'] = df['Close'].ewm(span=9, adjust=False).mean()
    df['EMA20'] = df['Close'].ewm(span=20, adjust=False).mean()
    df['EMA50'] = df['Close'].ewm(span=50, adjust=False).mean()
    df['VWAP'] = (df['Volume']*(df['High']+df['Low']+df['Close'])/3).cumsum()/df['Volume'].cumsum()
    bb_u, bb_m, bb_l = _bb(df['Close'])

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.04, row_heights=[0.72, 0.28])

    fig.add_trace(go.Candlestick(x=df.index, open=df['Open'], high=df['High'],
        low=df['Low'], close=df['Close'], name="",
        increasing_line_color="#00C853", decreasing_line_color="#FF5252",
        increasing_fillcolor="rgba(0,200,83,0.12)", decreasing_fillcolor="rgba(255,82,82,0.12)",
        line=dict(width=0.8), showlegend=False), row=1, col=1)

    fig.add_trace(go.Scatter(x=df.index, y=bb_u, line=dict(color='rgba(79,195,247,0.2)', width=0.8),
        name='BB Upper', showlegend=False), row=1, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=bb_l, line=dict(color='rgba(79,195,247,0.2)', width=0.8),
        fill='tonexty', fillcolor='rgba(79,195,247,0.04)', name='BB Lower', showlegend=False), row=1, col=1)

    fig.add_trace(go.Scatter(x=df.index, y=df['EMA9'], line=dict(color='#42A5F5', width=1),
        name='EMA 9'), row=1, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=df['EMA20'], line=dict(color='#AB47BC', width=1, dash='dot'),
        name='EMA 20'), row=1, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=df['MA50'], line=dict(color='#FFB300', width=1),
        name='MA 50'), row=1, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=df['MA200'], line=dict(color='#78909C', width=1),
        name='MA 200'), row=1, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=df['VWAP'], line=dict(color='rgba(255,255,255,0.3)', width=0.8, dash='dash'),
        name='VWAP'), row=1, col=1)

    if comparison_data:
        for i, (sym, series) in enumerate(comparison_data.items()):
            color = COMPARISON_COLORS[i % len(COMPARISON_COLORS)]
            fig.add_trace(go.Scatter(x=series.index, y=series.values,
                line=dict(color=color, width=1.5, dash='dot'),
                name=sym), row=1, col=1)

    colors = ["#00C853" if df['Close'].iloc[i] >= df['Open'].iloc[i] else "#FF5252" for i in range(len(df))]
    fig.add_trace(go.Bar(x=df.index, y=df['Volume'], name="Vol",
        marker=dict(color=colors, opacity=0.25, line=dict(width=0)), showlegend=False), row=2, col=1)

    fig.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=6, r=6, t=6, b=6), xaxis_rangeslider_visible=False,
        hovermode="x unified", height=440,
        font=dict(size=8, color="rgba(255,255,255,0.45)"),
        hoverlabel=dict(bgcolor="#1E2533", font_size=9, font_color="#FFF"),
        legend=dict(orientation="h", y=1.02, x=0, font=dict(size=8, color="rgba(255,255,255,0.35)"), bgcolor="rgba(0,0,0,0)"),
    )

    fig.update_xaxes(showgrid=False, zeroline=False, row=1, col=1)
    fig.update_xaxes(showgrid=False, zeroline=False, row=2, col=1,
        rangeselector=dict(
            buttons=list([
                dict(count=1, label="1M", step="month", stepmode="backward"),
                dict(count=3, label="3M", step="month", stepmode="backward"),
                dict(count=6, label="6M", step="month", stepmode="backward"),
                dict(count=1, label="1Y", step="year", stepmode="backward"),
                dict(count=5, label="5Y", step="year", stepmode="backward"),
                dict(step="all", label="All"),
            ]), bgcolor='rgba(22,27,34,0.9)', activecolor='rgba(79,195,247,0.2)',
            font=dict(color='rgba(255,255,255,0.45)', size=8), bordercolor='rgba(255,255,255,0.06)'))
    fig.update_yaxes(showgrid=True, gridcolor="rgba(255,255,255,0.03)", zeroline=False, tickprefix="$", row=1, col=1)
    fig.update_yaxes(showgrid=True, gridcolor="rgba(255,255,255,0.03)", zeroline=False, row=2, col=1)

    return fig
