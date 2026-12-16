# verify/15 — finance 周报管线（Phase 3，★组件常态化）

> 2026-11-17 首跑 / 11-18 凌晨落盘（冻结窗隔断） · 状态：**PASS——「数据→信号→回测→报告」全自动+周 cron 常态化**

## 问题
finance 线从组件验证（verify/5 数据+verify/6 回测）到**持续运营资产**的转化：一条命令产出周报。

## 产出（首跑 2026-11-17）
`verify/weekly/2026-11-17/`：summary.md + qs_report.html（quantstats 全量 tear sheet）
- 沪深300：1600 交易日，现价 **3979.80**，MA20/60 **空仓态**，同期买入持有 **+5.6%**（2020 至今全窗）
- 网格最优：f10/s40 Sharpe 0.30（快线组合在近窗震荡市占优——与 verify/6 全窗负 Sharpe 对照，窗口敏感性本身即信号）
- 周报 durable cron 已挂（每周一 08:12）

## 管线（tools/finance_weekly.py，~2 分钟/次）
akshare 新浪源 1600 行 → MA20/60 信号态 → vectorbt 13 组参数网格 → quantstats 报告 → summary.md

## 坑钉版（本轮三坑）
1. **akshare `index_zh_a_hist`=东财源**（想当然换函数踩回 verify/5 坑）——新浪正解=`stock_zh_index_daily`
2. **clash 死进程连带**：7890 拒连时国内金融源也被代理拖死——一律 `env -u` 去代理直连
3. 新浪 date 列为 datetime.date 型——过滤先 `pd.to_datetime()`

## 终判
finance 线四层齐（数据/回测/决策/运营）——**首个从验证升常态运营的弹药**。
