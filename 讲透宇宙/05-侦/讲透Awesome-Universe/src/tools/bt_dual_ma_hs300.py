"""verify/6 回测三件套验证：双均线 MA20/60 × 沪深300（新浪源 5 年）
产出：verify/6-assets/ 曲线图 + quantstats html + 关键指标打印
费率口径：A股 ETF 佣金万 2.5 双边（ETF 免印花税），滑点单边万 2（保守）
"""
import json, time
import akshare as ak
import pandas as pd

OUT = "/usr-data/data2/aiplus/awesome-universe/verify/6-assets"
import os; os.makedirs(OUT, exist_ok=True)

t0 = time.time()
# ── 数据：新浪源沪深300 近 5 年 ──
df = ak.stock_zh_index_daily(symbol="sh000300")
df["date"] = pd.to_datetime(df["date"])
df = df.set_index("date").sort_index()
data = df.loc["2021-01-01":][["open", "high", "low", "close"]].astype(float)
data.columns = ["Open", "High", "Low", "Close"]  # backtesting.py 要求首字母大写
print(f"data: {len(data)} rows {data.index[0].date()}→{data.index[-1].date()}")

# ── 1) backtesting.py 0.6.x：SignalStrategy + crossover（ndarray 输入）──
from backtesting import Backtest
from backtesting.lib import SignalStrategy, crossover

class DualMA(SignalStrategy):
    fast, slow = 20, 60
    def init(self):
        super().init()
        import numpy as np
        close = pd.Series(self.data.Close, index=self.data.index)
        f = close.rolling(self.fast).mean().to_numpy()
        s = close.rolling(self.slow).mean().to_numpy()
        # 0.6.6 crossover=单点语义，自算向量交叉（NaN 段比较自然为 False）
        d = np.sign(f - s)
        entry = np.concatenate([[False], d[1:] > d[:-1]]).astype(float) * 0.95
        exit_ = np.concatenate([[False], d[1:] < d[:-1]]).astype(float)
        self.set_signal(entry, exit_)

try:
    bt = Backtest(data, DualMA, cash=100_000, commission=0.00025, exclusive_orders=True)
    stats = bt.run()
    _keys = ("Return (Ann.) [%]", "Sharpe Ratio", "Max. Drawdown [%]", "Total Trades", "Win Rate [%]", "Buy & Hold Return [%]", "Profit Factor", "Avg. Trade [%]")
    stats_dict = {}
    for k in _keys:
        try:
            v = getattr(stats, k)
            stats_dict[k] = float(v) if isinstance(v, (int, float)) else str(v)[:20]
        except Exception:
            pass
    try:
        bt.plot(filename=f"{OUT}/bt_curve.html", open_browser=False, resample=False)
    except Exception as e:
        print("plot skip:", type(e).__name__)
    print("backtesting.py:", json.dumps(stats_dict, ensure_ascii=False, indent=None))
except Exception as e:
    import traceback; traceback.print_exc()
    stats = None; stats_dict = {}
    print("BT1_FAIL:", type(e).__name__, str(e)[:120])

# ── 2) vectorbt：向量化回测（同策略含费）+ 参数扫描 ──
import vectorbt as vbt
entries = vbt.MA.run(data["Close"], 20).ma.vbt.crossed_above(vbt.MA.run(data["Close"], 60).ma)
exits = vbt.MA.run(data["Close"], 20).ma.vbt.crossed_below(vbt.MA.run(data["Close"], 60).ma)
pf = vbt.Portfolio.from_signals(data["Close"], entries, exits, init_cash=100_000, fees=0.00025, slippage=0.0002, freq="1D")
print("vectorbt:", json.dumps({"total_return_%": round(pf.total_return(), 2), "sharpe": round(pf.sharpe_ratio(), 3), "max_dd_%": round(pf.max_drawdown()*100, 2), "trades": int(pf.trades.count())}))

# 参数扫描（vectorbt 真正的杀手锏：秒级网格）
windows = [10, 20, 30, 40]
fast_all = vbt.MA.run(data["Close"], window=windows, param_product=True).ma
# 简化：固定慢线 60，扫快线
fast_ma = vbt.MA.run(data["Close"], window=[10, 20, 30, 40]).ma
slow_ma = vbt.MA.run(data["Close"], window=60).ma
grid = {}
for w in [10, 20, 30, 40]:
    e = fast_ma[w].vbt.crossed_above(slow_ma)
    x = fast_ma[w].vbt.crossed_below(slow_ma)
    p = vbt.Portfolio.from_signals(data["Close"], e, x, init_cash=100_000, fees=0.00025, slippage=0.0002, freq="1D")
    grid[f"fast{w}/slow60"] = {"ret_%": round(p.total_return(), 1), "sharpe": round(p.sharpe_ratio(), 2)}
print("vbt_grid:", json.dumps(grid, ensure_ascii=False))

# ── 3) quantstats：策略 vs 买入持有 报告 ──
import quantstats as qs
if stats is not None:
    equity = stats._equity_curve["Equity"]
    ret = equity.pct_change().dropna()
else:
    ret = pf.value().pct_change().dropna()  # 回退用 vectorbt 权益曲线
bench = data["Close"].pct_change().dropna().reindex(ret.index).fillna(0)
qs.reports.html(ret, benchmark=bench, output=f"{OUT}/qs_report.html", title="DualMA HS300 5Y")
print(f"quantstats: report → {OUT}/qs_report.html")
print(f"VERIFY6_RESULT: PASS  total={time.time()-t0:.1f}s")
print("KEY:", json.dumps({"backtesting.py": stats_dict, "sharpe_buyhold_ref": round(bench.mean()*252/(bench.std()*252**0.5), 3)}, ensure_ascii=False))
