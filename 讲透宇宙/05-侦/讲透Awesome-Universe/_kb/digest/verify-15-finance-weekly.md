---
unit: verify-15-finance-weekly
title: 验证 15：finance 周报管线
type: record
source: verify/15-finance-weekly.md
level: 工程
topics: [验证记录, finance 线, 周报管线, akshare 新浪源, stock_zh_index_daily, vectorbt 参数网格, quantstats, 去代理直连, durable cron]
related: [verify-05-akshare, verify-06-backtest-suite, card-finance]
---
# 验证 15：finance 周报管线——akshare→MA 信号→vectorbt 网格→quantstats 报告一条命令跑通，并挂周 cron 常态化（23 行）
2026-11-17 首跑、11-18 凌晨落盘的验证记录（L3）：把已验证的数据与回测组件接成「数据→信号→回测→报告」全自动管线（L3、L15），状态 PASS。对 agent 的用处：要复用这条周报管线时，直接拿函数名、网格规模、首跑数字与三条坑。

## 根本价值
回答「组件验证过了，怎么变成持续运营资产」——目标是「一条命令产出周报」（L6）。独特之处：终判称它为 finance 线首个从验证升常态运营的弹药，数据/回测/决策/运营四层齐（L23）。

## 关键结论
- 问题：finance 线从组件验证（verify/5 数据＋verify/6 回测）转向持续运营资产，一条命令产出周报（L6）。
- 管线（tools/finance_weekly.py，~2 分钟/次）：akshare 新浪源 1600 行 → MA20/60 信号态 → vectorbt 13 组参数网格 → quantstats 报告 → summary.md（L14-15）。
- 首跑产出落 `verify/weekly/2026-11-17/`：summary.md + qs_report.html（quantstats 全量 tear sheet）（L9）。
- 首跑数字：沪深300 1600 交易日，现价 3979.80，MA20/60 空仓态，同期买入持有 +5.6%（2020 至今全窗）（L10）。
- 网格最优 f10/s40 Sharpe 0.30——快线组合在近窗震荡市占优，与 verify/6 全窗负 Sharpe 对照；源件把「窗口敏感性本身即信号」（L11）。
- 常态化：周报 durable cron 已挂，每周一 08:12（L12）。
- 坑 1：akshare `index_zh_a_hist` 是东财源，想当然换函数会踩回 verify/5 的坑；新浪正解＝`stock_zh_index_daily`（L18）。
- 坑 2：clash 死进程连带——7890 拒连时国内金融源也被代理拖死，一律 `env -u` 去代理直连（L19）。
- 坑 3：新浪 date 列是 datetime.date 型，过滤前先 `pd.to_datetime()`（L20）。

## 去哪查
- L1-3 文首：首跑／落盘时间与状态（PASS）
- L5-7 问题：从组件验证到持续运营资产
- L8-13 产出（首跑 2026-11-17）：产物路径、首跑数字、周 cron
- L14-16 管线：tools/finance_weekly.py 五步链
- L17-21 坑钉版（本轮三坑）：L18 数据源函数／L19 代理／L20 date 类型
- L22-23 终判：finance 线四层齐

## 何时来查
- 问「想每周自动出一份 A 股策略回测报告，有没有已验证的管线」→ 先读本 digest，再读 L14-15、L12
- 问「akshare 取指数日线该用哪个函数、为什么代理会拖死国内金融源」→ 读 L17-21
- 问「周报首跑的结果是多少」→ 读 L8-13

## 局限与勘误
- 首跑最优 f10/s40 的 Sharpe 0.30 只是在近窗占优，与 verify/6 的全窗负 Sharpe 相反（L11）；两种窗口结论相反，引用时须带窗口口径。
- 源件自记落盘受冻结窗隔断：11-17 首跑、11-18 凌晨才落盘（L3）。
- 周报 cron「已挂」（L12）是 11-17 当时的状态，此后是否每周如期产出，本件未回填。
- 源件未见验收 caveat。
