import os
import MetaTrader5 as mt5
import pandas as pd
from config import MT5_PATH, SYMBOLS, TIMEFRAME, CANDLE_COUNT


def check_connection():
    terminal = mt5.terminal_info()
    if terminal is None or not terminal.connected:
        raise RuntimeError("MT5 disconnected")


def disconnect():
    mt5.shutdown()


def price_digits(symbol):
    info = mt5.symbol_info(symbol)
    return info.digits if info else 5


def connect_mt5():
    print("Connecting to existing MT5 terminal...")
    if not os.path.isfile(MT5_PATH):
        raise FileNotFoundError(MT5_PATH)
    if not mt5.initialize(MT5_PATH, timeout=60000):
        raise RuntimeError(f"MT5 connection failed: {mt5.last_error()}")
    terminal = mt5.terminal_info()
    account = mt5.account_info()
    if terminal is None or not terminal.connected:
        mt5.shutdown()
        raise RuntimeError("MT5 is disconnected")
    if account is None:
        mt5.shutdown()
        raise RuntimeError("No authenticated account")
    print("=" * 50)
    print("MT5 CONNECTED SUCCESSFULLY")
    print("Account:", account.login)
    print("Server:", account.server)
    print("Balance:", account.balance)
    print("Equity:", account.equity)
    print("Currency:", account.currency)
    print("=" * 50)


def initialize_symbols():
    available_symbols = []
    for symbol in SYMBOLS:
        if mt5.symbol_info(symbol) is None:
            print(f"Symbol not found: {symbol}")
            continue
        if not mt5.symbol_select(symbol, True):
            print(f"Unable to select: {symbol}")
            continue
        available_symbols.append(symbol)
        print(f"Enabled: {symbol}")
    if not available_symbols:
        raise RuntimeError("No configured symbols available")
    return available_symbols


def get_candles(symbol):
    rates = mt5.copy_rates_from_pos(
        symbol, getattr(mt5, "TIMEFRAME_" + TIMEFRAME), 0, CANDLE_COUNT
    )
    if rates is None or len(rates) == 0:
        print(f"No data: {symbol}, {mt5.last_error()}")
        return None
    df = pd.DataFrame(rates)
    df["time"] = pd.to_datetime(df["time"], unit="s", utc=True)
    return df.sort_values("time")
