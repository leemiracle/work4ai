"""verify/15：finance 周报管线（全自动：数据→信号→回测→报告）
组件=verify/5(akshare)+verify/6(回测三件套) 全复用；产物归档 weekly/<date>/
"""
import sys, os, json, datetime
import pandas as pd
import akshare as ak

BASE = "/usr-data/data2/aiplus/awesome-universe/verify/weekly"
today = datetime.date.today().isoformat()
OUT = f"{BASE}/{today}"
os.makedirs(OUT, exist_ok=True)

# 1. 数据（新浪源，verify/5 钉版）
df = ak.stock_zh_index_daily(symbol="sh000300")  # 新浪源（verify/5 钉版：东财限流+代理坑）
df = df[pd.to_datetime(df["date"]) >= "2020-01-01"]
data = df.rename(columns={"date": "Date", "open": "Open", "high": "High", "low": "Low", "close": "Close", "volume": "Volume"})[["Date", "Open", "High", "Low", "Close", "Volume"]]
data["Date"] = pd.to_datetime(data["Date"])
data = data.set_index("Date").tail(1600)  # 近 6 年+ 全量参数扫描窗口
rows = len(data)

# 2. 信号状态（双均线 verify/6 范式）
fast, slow = data["Close"].rolling(20).mean(), data["Close"].rolling(60).mean()
last_close = float(data["Close"].iloc[-1])
pos = int(fast.iloc[-1] > slow.iloc[-1])
cross = "金叉" if (fast.iloc[-1] > slow.iloc[-1]) and (fast.iloc[-2] <= slow.iloc[-2]) else \
        "死叉" if (fast.iloc[-1] < slow.iloc[-1]) and (fast.iloc[-2] >= slow.iloc[-2]) else "持仓态" if pos else "空仓态"

# 3. 回测（vectorbt 网格，verify/6 钉版 freq）
import vectorbt as vbt
import numpy as np
windows = [5, 10, 20, 30, 40]
best = None
grid = {}
for f in windows:
    for s in [40, 60, 90]:
        if f >= s: continue
        e = vbt.MA.run(data["Close"], f).ma.vbt.crossed_above(vbt.MA.run(data["Close"], s).ma)
        x = vbt.MA.run(data["Close"], f).ma.vbt.crossed_below(vbt.MA.run(data["Close"], s).ma)
        p = vbt.Portfolio.from_signals(data["Close"], e, x, init_cash=100_000, fees=0.00025, slippage=0.0002, freq="1D")
        r = float(p.total_return() * 100); sr = float(p.sharpe_ratio())
        grid[f"f{f}/s{s}"] = {"ret%": round(r, 2), "sharpe": round(sr, 2)}
        if best is None or sr > best[1]: best = (f"f{f}/s{s}", sr, r)
bh = float((data["Close"].iloc[-1] / data["Close"].iloc[0] - 1) * 100)

# 4. quantstats 报告
import quantstats as qs
rets = data["Close"].pct_change().dropna()
qs.reports.html(rets, title=f"HS300 weekly {today}", output=f"{OUT}/qs_report.html")

# 5. md 摘要
md = f"""# 沪深300 周报 {today}

- 数据：{rows} 交易日（至 {data.index[-1].date()}，新浪源 {today} 拉取）
- 现价 **{last_close:.2f}**；MA20/60 状态：**{cross}**（{'持有多头视角' if pos else '空头/观望视角'}）
- 同期买入持有：**{bh:+.1f}%**
- 双均线网格最优（近窗口）：**{best[0]}** Sharpe {best[1]:.2f} / 收益 {best[2]:+.1f}%
- 参数网格：{json.dumps(grid, ensure_ascii=False)}

产物：qs_report.html（全量 tear sheet）
"""
open(f"{OUT}/summary.md", "w").write(md)
print(f"WEEKLY_OK {today} rows={rows} close={last_close:.2f} sig={cross} bh={bh:+.1f}% best={best[0]}({best[1]:.2f})")
