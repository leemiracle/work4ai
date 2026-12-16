---
unit: verify-06-backtest-suite
title: 验证 6：回测三件套×A股数据（finance）
type: record
source: verify/6-backtest-suite.md
level: 工程
topics: [验证记录, finance 线, 回测三件套, vectorbt, backtesting.py, quantstats, 双引擎交叉验证, 双均线 MA20/60, pip 包名 backtesting, API 断代, OHLC 列名]
related: [verify-05-akshare, verify-15-finance-weekly, card-finance]
---
# 验证 6：vectorbt＋backtesting.py＋quantstats 在 akshare 新浪源沪深300 上跑通「数据→信号→回测→报告」，双引擎互证判 PASS（34 行）
2026-11-13 跨死机恢复完成的实验＋对照记录（L3）：双均线 MA20/60 策略在沪深300 2021-01→2026-11-12 上回测，两引擎结果量级一致（L8、L13）。对 agent 的用处：一是拿回测件的真实数字与「负期望也是成果」的解读，二是抄走四条安装/API 配方坑——这些坑光看网上教程会全部踩中。

## 根本价值
回答「开源回测三件套能否在 A 股数据上走完全链」（L6）。独特之处是双引擎交叉验证（L3）加上一条反向洞察：策略总收益 -0.2%，但同期买入持有 -23.2%，即跑赢持有 23 个百分点（L17）。

## 关键结论
- 假设（RATING #5）：vectorbt＋backtesting.py＋quantstats 在 akshare 新浪源 A股数据上可完成「数据→信号→回测→报告」全链（L6）。
- 实验设定：沪深300 sh000300，2021-01→2026-11-12，双均线 MA20/60，佣金万2.5 双边＋滑点万2（L8）。
- backtesting.py 0.6.6（事件驱动）：年化 -3.19%、Sharpe -0.34、回撤 -28.2%、5 笔、胜率 20%、Profit Factor 0.52（L12）。
- vectorbt 1.2.1（向量化）：总收益 -0.2%、Sharpe -0.38、回撤 -31.1%、15 笔——出场语义差异致笔数不同，收益量级一致（L13）。
- quantstats 0.0.86：产出 `verify/6-assets/qs_report.html` 完整报告（策略 vs benchmark）（L14）。
- 参数扫描（vectorbt）：fast10/20/30/40×slow60 全网格秒级，全部负 Sharpe（-0.25~-0.79）（L15）。
- 反向洞察：同期买入持有 -23.2%（2021 高点后下行区间），双均线 -0.2% 实际跑赢持有 23 个百分点，代价是 28% 回撤与极低交易频率；「趋势跟随在下行市的价值=少亏」在 A股 5 年真实数据＋费率下复现（L17）。
- 产物：`verify/6-assets/bt_curve.html`（backtesting.py 交互图）、`qs_report.html`（quantstats 报告）（L20）；可复现脚本 `tools/bt_dual_ma_hs300.py`，finance Phase 2 原型直接改用（L21）。
- 配方：venv＝`~/aiplus-venvs/finance`，akshare 与三件套共存 OK（L24）。
- 坑：pip 包名＝`backtesting`（无 .py 后缀）——仓名 backtesting.py 与 pip 包名不同，PyPI 规范化名 backtesting-py 不存在；镜像装 0.6.6 一步到位（L25）。
- 坑：backtesting.py 0.6.x API 断代（vs 0.3.3 教材）——无 `lib.SMA`；`crossover()` 改单点布尔语义（非向量）；`I()` 只收 callable；`_Stats` 无 `_asdict()`；`SignalStrategy.set_signal(entry_size, exit_portion)`；网络旧教程全部失效，以本脚本为 0.6.x 范式模板（L26）。
- 坑：vectorbt 1.2.1 `from_signals` 需显式 `freq="1D"`，否则 Sharpe 计算抛 Index frequency None（L27）；backtesting 要列名首字母大写 OHLC 而 akshare 新浪源小写，桥接层 `.columns = ["Open",...]`（L28）。
- 终判：★核心弹药「已验证」，全链 14 秒可复现，双引擎交叉验证一致，RATING #5 假设成立（L34）。

## 去哪查
- L1-3 文首：日期（跨死机恢复完成）、实践类型、状态
- L5-7 问题（RATING #5 假设）
- L8-18 结果：L8 设定／L12-15 四行表／L17 反向洞察
- L19-22 产物：两个 HTML 与可复现脚本
- L23-29 配方与坑钉版：L24 venv／L25 包名／L26 API 断代／L27 freq／L28 列名
- L30-32 死机归因记录（失败四义）
- L33-34 终判

## 何时来查
- 问「想用开源回测件跑 A 股策略，有没有已验证的组合和脚本」→ 先读本 digest，再读 L19-22、L33-34
- 问「backtesting.py 装不上、网上示例跑不通」→ 读 L25-26
- 问「双均线在沪深300 近几年到底表现如何」→ 读 L8-17，并对照 verify-15-finance-weekly 的 L10-11（不同窗口结论相反）

## 局限与勘误
- 结果是负期望：两引擎 Sharpe 均为负（L12-13），全网格参数扫描也全部负 Sharpe（L15）；源件的正面解读只建立在「比买入持有少亏」上（L17）。
- 两引擎笔数不同（5 笔 vs 15 笔），源件归因于出场语义差异（L13）；「一致性」列的对勾写在 backtesting.py 行、vectorbt 行留空（L12-13）。
- L17 只写「28% 回撤」一个数，而两引擎分别是 -28.2% 与 -31.1%（L12-13、L17）。
- 源件自记：宿主机死机＝实验条件中断，非假设/设计问题；恢复后脚本幂等重跑，13 次迭代内收敛（L31）。
- 源件未见验收 caveat。
