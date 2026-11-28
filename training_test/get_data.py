import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime

mt5.initialize()

rates = mt5.copy_rates_range(
    "EURUSD", mt5.TIMEFRAME_M1,
    datetime(2019, 1, 1), datetime(2019, 1, 31)
)

df = pd.DataFrame(rates)
df["ts"] = pd.to_datetime(df["time"], unit="s")
df = df.rename(columns={"tick_volume": "volume"})
df = df[["ts", "open", "high", "low", "close", "volume"]]

df.to_csv("eurusd_m1.csv", index=False)
mt5.shutdown()

liste_currencies = [
    {"symbol": "EURUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "GBPUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "USDJPY", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "AUDUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "USDCAD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "USDCHF", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "NZDUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "EURGBP", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "EURJPY", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "GBPJPY", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
]

liste_cryptos = [
    {"symbol": "BTCUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "ETHUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "LTCUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "XRPUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "BCHUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "ADAUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "DOGEUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "SOLUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "LINKUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "XLMUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
]

liste_synthetics = [
    {"symbol": "XAUUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "XAGUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "WTIUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "BRENTUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "XPTUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "XPDUSD", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "NGAS", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "COPPER", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "US30", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
    {"symbol": "NAS100", "start_date": datetime(2019, 1, 1), "end_date": datetime(2019, 1, 31)},
]

folder_name = "data"

def download(symbol, timeframe, start_date, end_date):
    mt5.initialize()
    rates = mt5.copy_rates_range(symbol, timeframe, start_date, end_date)
    df = pd.DataFrame(rates)
    df["ts"] = pd.to_datetime(df["time"], unit="s")
    df = df.rename(columns={"tick_volume": "volume"})
    df = df[["ts", "open", "high", "low", "close", "volume"]]
    mt5.shutdown()
    return df

for symbol in liste_currencies + liste_cryptos + liste_synthetics:
    df = download(symbol, mt5.TIMEFRAME_M1, datetime(2019, 1, 1), datetime(2019, 1, 31))
    df.to_csv(f"{folder_name}/{symbol}_m1.csv", index=False)