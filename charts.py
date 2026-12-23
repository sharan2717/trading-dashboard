import plotly.graph_objects as go
from config import CHART_HEIGHT, TIMEFRAME
from market import get_candles, price_digits


def get_chart_id(symbol):
    return f"{symbol.replace('.', '_')}-{TIMEFRAME}"


def create_chart(symbol):
    df = get_candles(symbol)
    if df is None:
        return go.Figure().update_layout(
            title=f"{symbol} | {TIMEFRAME} | No data",
            template="plotly_dark",
            height=CHART_HEIGHT,
        )
    fig = go.Figure()
    fig.add_trace(
        go.Candlestick(
            x=df["time"],
            open=df["open"],
            high=df["high"],
            low=df["low"],
            close=df["close"],
            name=symbol,
            increasing_line_color="#00C853",
            decreasing_line_color="#FF5252",
            increasing_fillcolor="#00C853",
            decreasing_fillcolor="#FF5252",
        )
    )
    digits = price_digits(symbol)
    latest_price = float(df.iloc[-1]["close"])
    # Current price line
    fig.add_hline(
        y=latest_price,
        line_dash="dot",
        line_color="#94A3B8",
        line_width=1,
        annotation_text=f"{latest_price:.{digits}f}",
        annotation_position="top right",
    )
    fig.update_layout(
        title=f"{symbol} | {TIMEFRAME} | {latest_price:.{digits}f}",
        template="plotly_dark",
        paper_bgcolor="#131722",
        plot_bgcolor="#131722",
        height=CHART_HEIGHT,
        margin=dict(l=15, r=60, t=45, b=40),
        xaxis_rangeslider_visible=False,
        showlegend=False,
        dragmode="pan",
        uirevision=get_chart_id(symbol),
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor="#252A36",
        rangeslider_visible=False,
        title="Time (UTC)",
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#252A36",
        side="right",
        tickformat=f".{digits}f",
        fixedrange=False,
    )
    return fig
