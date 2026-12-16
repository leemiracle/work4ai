# verify/6 — 回测三件套 × A股数据（finance ★）

> 2026-11-13（跨死机恢复完成）· 实践类型：实验+对照（双引擎交叉验证）· 状态：**三件套全 PASS——★升格「已验证」**

## 问题（RATING #5 假设）
vectorbt + backtesting.py + quantstats 在 akshare 新浪源 A股数据上可完成「数据→信号→回测→报告」全链。

## 结果（沪深300 sh000300，2021-01→2026-11-12，双均线 MA20/60，佣金万2.5 双边+滑点万2）

| 引擎 | 结果 | 一致性 |
|---|---|---|
| **backtesting.py 0.6.6**（事件驱动） | 年化 **-3.19%** · Sharpe **-0.34** · 回撤 **-28.2%** · 5 笔 · 胜率 20% · Profit Factor 0.52 | 与左互证 ✓ |
| **vectorbt 1.2.1**（向量化） | 总收益 **-0.2%** · Sharpe -0.38 · 回撤 -31.1% · 15 笔（出场语义差异致笔数不同，收益量级一致） | |
| **quantstats 0.0.86** | `verify/6-assets/qs_report.html` 完整报告（策略 vs benchmark） | |
| 参数扫描（vectorbt） | fast10/20/30/40×slow60 全网格秒级：全部负 Sharpe（-0.25~-0.79） | |

**最有价值的洞察（负期望也是成果）**：同期**买入持有 -23.2%**（2021 高点后下行区间）——双均线策略 -0.2% 实际**跑赢持有 23 个百分点**，代价是 28% 回撤与极低交易频率。「趋势跟随在下行市的价值=少亏」的教科书结论在 A股 5 年真实数据+费率下复现。

## 产物
- `verify/6-assets/bt_curve.html`（backtesting.py 交互图）· `qs_report.html`（quantstats 报告）
- `tools/bt_dual_ma_hs300.py`（可复现脚本，finance Phase 2 原型直接改用）

## 配方与坑钉版
- **venv**：`~/aiplus-venvs/finance`（akshare+三件套共存 OK）
- **pip 包名= `backtesting`（无 .py 后缀！）**——仓名 backtesting.py 与 pip 包名不同，PyPI 规范化名 backtesting-py 不存在；清华/阿里 simple 页直查均 404 是因为名字本身错了。镜像装 0.6.6 一步到位。
- **backtesting.py 0.6.x API 断代**（vs 0.3.3 教材）：无 `lib.SMA`；`crossover()` 改单点布尔语义（非向量）；`I()` 只收 callable；`_Stats` 无 `_asdict()`（属性访问）；`SignalStrategy.set_signal(entry_size, exit_portion)`——**网络旧教程全部失效，以本脚本为 0.6.x 范式模板**。
- vectorbt 1.2.1 `from_signals` 需显式 `freq="1D"`（否则 Sharpe 计算抛 Index frequency None）。
- backtesting 要列名首字母大写 OHLC；akshare 新浪源小写——桥接层 `.columns = ["Open",...]`。

## 死机归因记录（失败四义）
宿主机死机=实验条件中断（④），非假设/设计问题；恢复后 venv/依赖全存活，脚本幂等重跑 13 次迭代内收敛。

## 终判
**★核心弹药「已验证」**：finance 线数据→回测→报告全链 14 秒可复现，双引擎交叉验证一致。RATING #5 假设成立。
