#!/usr/bin/env python3
"""
Backtest multi-actifs crypto : une logique, un seul jeu de paramètres,
normalisation par la volatilité, test sur des actifs jamais vus.

Installation :  pip install ccxt pandas numpy
Utilisation  :
    python backtest_multi_crypto.py --synthetic   # test de sanité (données aléatoires)
    python backtest_multi_crypto.py               # données réelles Binance (validation)
    python backtest_multi_crypto.py --final       # + test final (à ne lancer QU'UNE fois)

Stratégie d'exemple (volontairement simple) : momentum long/short.
Signal = signe du rendement sur N heures, taille = cible de volatilité / volatilité réalisée.
Remplacez `backtest()` par votre propre logique en gardant la même structure.
"""
import argparse
import os

import numpy as np
import pandas as pd

# ------------------------------------------------------------------ CONFIG
PPY = 24 * 365                                   # périodes par an (bougies 1h, marché 24/7)
TRAIN_ASSETS = ["BTC/USDT", "ETH/USDT", "BNB/USDT"]
UNSEEN_ASSETS = ["SOL/USDT", "ADA/USDT", "XRP/USDT", "LINK/USDT"]

TRAIN = (None, "2022-12-31")
VAL = ("2023-01-01", "2024-12-31")
TEST = ("2025-01-01", None)                      # touché une seule fois (--final)

LOOKBACKS = [24, 72, 168, 336, 720]              # petite grille = peu de data snooping
VOL_WINDOW = 24 * 20                             # 20 jours
TARGET_VOL = 0.20                                # volatilité annuelle visée par actif
MAX_LEVERAGE = 2.0
COST_BPS = 6                                     # frais + slippage par unité de turnover (aller simple)


# ------------------------------------------------------------------ DONNÉES
def download(symbol, start="2019-01-01T00:00:00Z", tf="1h"):
    """Télécharge l'historique OHLCV via ccxt (Binance) avec cache local."""
    path = f"data/{symbol.replace('/', '_')}_{tf}.csv"
    if os.path.exists(path):
        return pd.read_csv(path, index_col=0, parse_dates=True)
    import ccxt
    ex = ccxt.binance({"enableRateLimit": True})
    since, rows = ex.parse8601(start), []
    while True:
        batch = ex.fetch_ohlcv(symbol, tf, since=since, limit=1000)
        if not batch:
            break
        rows += batch
        since = batch[-1][0] + 1
        if len(batch) < 1000:
            break
    df = pd.DataFrame(rows, columns=["ts", "open", "high", "low", "close", "volume"])
    df.index = pd.to_datetime(df.pop("ts"), unit="ms")
    df = df[~df.index.duplicated()].sort_index()
    os.makedirs("data", exist_ok=True)
    df.to_csv(path)
    return df


def synthetic(seed, annual_vol):
    """Marche aléatoire sans aucun avantage : une stratégie honnête doit y être ~0 (ou négative après coûts)."""
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2019-01-01", "2026-01-01", freq="h", inclusive="left")
    r = rng.normal(0, annual_vol / np.sqrt(PPY), len(idx))
    return pd.DataFrame({"close": 100 * np.exp(np.cumsum(r))}, index=idx)


# ------------------------------------------------------------------ STRATÉGIE
def backtest(df, lookback):
    """
    Retourne un DataFrame avec le rendement de l'actif (ret) et le PnL net de la stratégie (pnl).
    Tous les indicateurs sont causaux et la position est décalée d'une bougie (pas de look-ahead).
    """
    close = df["close"]
    ret = close.pct_change()
    signal = np.sign(np.log(close).diff(lookback))
    vol = ret.rolling(VOL_WINDOW).std() * np.sqrt(PPY)         # volatilité annualisée
    pos = (signal * TARGET_VOL / vol).clip(-MAX_LEVERAGE, MAX_LEVERAGE)
    pos = pos.shift(1)                                          # décision à t, exécution sur t+1
    turnover = pos.diff().abs()
    pnl = pos * ret - turnover * COST_BPS / 1e4
    return pd.DataFrame({"ret": ret, "pnl": pnl}).dropna()


# ------------------------------------------------------------------ MÉTRIQUES
def stats(r):
    if len(r) < 100 or r.std() == 0:
        return dict(sharpe=np.nan, ann_ret=np.nan, max_dd=np.nan)
    equity = (1 + r).cumprod()
    return dict(
        sharpe=r.mean() / r.std() * np.sqrt(PPY),
        ann_ret=r.mean() * PPY,
        max_dd=(equity / equity.cummax() - 1).min(),
    )


def report(title, assets, data, lookback, period):
    rows, pnls = [], {}
    for a in assets:
        bt = backtest(data[a], lookback)
        p = bt["pnl"].loc[period[0]:period[1]]
        b = bt["ret"].loc[period[0]:period[1]]
        if len(p) < 500:
            continue
        pnls[a] = p
        rows.append({"actif": a, **stats(p), "buy&hold_sharpe": stats(b)["sharpe"]})
    if not rows:
        print(f"\n{title}: pas assez de données.")
        return
    rows.append({"actif": "PORTEFEUILLE", **stats(pd.concat(pnls.values(), axis=1).mean(axis=1))})
    print(f"\n=== {title} | lookback={lookback}h | {period[0] or 'début'} -> {period[1] or 'fin'} ===")
    print(pd.DataFrame(rows).set_index("actif").round(2).to_string())


# ------------------------------------------------------------------ PROGRAMME
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true", help="données aléatoires (test de sanité)")
    ap.add_argument("--final", action="store_true", help="lance le test final (une seule fois !)")
    args = ap.parse_args()

    assets = TRAIN_ASSETS + UNSEEN_ASSETS
    if args.synthetic:
        data = {a: synthetic(i, 0.6 + 0.1 * i) for i, a in enumerate(assets)}
    else:
        data = {a: download(a) for a in assets}

    # 1) Choix du paramètre sur l'ENTRAÎNEMENT, actifs d'entraînement uniquement
    print(f"Grille testée : {len(LOOKBACKS)} combinaisons (gardez ce nombre en tête : data snooping)")
    scores = []
    for lb in LOOKBACKS:
        sh = [stats(backtest(data[a], lb)["pnl"].loc[TRAIN[0]:TRAIN[1]])["sharpe"] for a in TRAIN_ASSETS]
        scores.append((lb, np.nanmean(sh), np.nanmin(sh)))
        print(f"  lookback={lb:4d}h  Sharpe moyen={scores[-1][1]:6.2f}  pire actif={scores[-1][2]:6.2f}")
    best = max(scores, key=lambda s: s[1])[0]
    print(f"-> paramètre retenu : {best}h (identique pour tous les actifs)")

    # 2) Validation : mêmes actifs, période suivante / actifs jamais vus, mêmes dates que l'entraînement
    report("VALIDATION - actifs d'entraînement, période hors-échantillon", TRAIN_ASSETS, data, best, VAL)
    report("VALIDATION - actifs JAMAIS VUS, période d'entraînement", UNSEEN_ASSETS, data, best, TRAIN)
    report("VALIDATION - actifs JAMAIS VUS, période hors-échantillon", UNSEEN_ASSETS, data, best, VAL)

    # 3) Test final, à ne lancer qu'une fois, sans retoucher aux paramètres ensuite
    if args.final:
        report("TEST FINAL - tous les actifs", assets, data, best, TEST)
    else:
        print("\n(Test final non lancé. Utilisez --final une seule fois quand la stratégie est figée.)")


if __name__ == "__main__":
    main()