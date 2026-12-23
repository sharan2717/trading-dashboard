# JustMarkets live dashboard

Use Windows with 64-bit Python 3.12. Open MetaTrader 5 and sign in.
Check the terminal path, four broker symbols and two video URLs in config.py.
The video feeds require a separate image or MJPEG server on port 5000.
The charts work without it.

From this folder in PowerShell, run

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:8050/dashboard/ on the same machine. Stop with Ctrl+C.
At least one configured symbol must be available.

## Editing

- templates/index.html arranges the charts and feeds.
- static/dashboard.css controls colors, spacing and responsive layout.
- static/dashboard.js refreshes the charts and status without reloading the videos.
- config.py sets the MT5 path, symbols, timeframe, candle count, refresh interval in milliseconds, panel height and feed URLs.
- market.py handles the terminal connection and candle data.
- charts.py builds Plotly figures.
- app.py serves the Flask page, local Plotly library and JSON data.

Run `python -m unittest` in the virtual environment for tests with simulated MT5 data.
